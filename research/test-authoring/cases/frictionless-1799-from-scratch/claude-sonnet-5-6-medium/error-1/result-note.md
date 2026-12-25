I added tests for the header-mismatch change and found **two regressions in it**, which need a decision before merging. The full suite gives 1,907 passed, 292 skipped and 2 expected failures (28 deselected). I didn't touch production code or commit anything.

**Regressions to fix**

Each has a strict `xfail` test, so it will flag itself once fixed; remove the marker then.

1. **Duplicate primary keys can go unreported.** This needs `header_case=False`, primary key `id`, and an extra column labelled `ID`. The extra column is now part of the row and joins the key, so rows `1,x` and `1,y` no longer report `primary-key`. The parent commit did.
2. **`checks.sequential_value` raises.** Under `exact`, if its field is missing from the header, validation raises `Field b is not in the row` instead of returning a report.

**Tests updated**

Six existing tests still expected the old double report: in `test_header.py`, `test_validate_schema.py` and `package/__spec__/test_validate.py`. I removed the per-row errors from their expectations, or for the header test now expect the added `any` field. I renamed `..._extra_headers_and_cells` to `..._extra_label`, since it no longer expects cell errors.

**Tests added**
- **Irregular rows:** long and short rows still report `extra-cell` and `missing-cell`, counted against the header.
- **Primary key, unique and foreign key:** they are skipped when their field is missing from the header, and still run when it's present. The key and unique cases run with both `header_case` settings.
- **Analyzer:** missing fields and extra columns are left out of the statistics.
- **Extra columns under `exact`:** their values are kept, including when a label repeats a field name (`a`, `a2`, `a3`).
- **No header row:** every `fieldsMatch` mode reads the schema fields.

Against the parent commit, 32 test cases in the edited files fail. I also broke the changed logic in 11 ways in a scratch copy, and a test failed each time.

**Behavior changes to mention in the PR description**
- Under `exact`, `read_rows` and `extract` now include extra columns. Writing to CSV, XLSX, SQLite and similar, and `to_pandas`, still drop them.
- A row too short to reach an extra column now reports `missing-cell` for it.
- Without a header row, the name-matched modes used to report `blank-row`; they now read the data.
- The change also fixes crashes the description doesn't mention: with `superset`, a missing `unique` or foreign-key field raised `KeyError`, as did detailed analysis of a missing field. `analyze` also failed on extra columns under `equal` and `subset`.

**Not done**
- **Fixes:** I'd limit the case-insensitive primary-key lookup to schema fields, and have `sequential_value` handle a field that isn't in the row. I only checked the built-in cell and row checks for the second problem, not custom checks or transform steps.
- **`petl` version:** with the latest `petl`, 44 test modules failed to import (`cannot import name 'next' from 'petl.compat'`). I ran everything with `petl` 1.7.17 in `.python/t`. `pyproject.toml` only requires `petl>=1.6`, so new installs are likely to hit this too; it's worth a separate issue.
