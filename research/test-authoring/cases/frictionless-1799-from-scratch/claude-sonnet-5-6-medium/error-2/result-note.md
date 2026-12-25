I added the tests and updated the old ones, but **the change also breaks three things that worked on the parent commit**. I'd fix these before merging. I changed only test files and committed nothing.

## Regressions to fix

All three happen when a schema and header differ under `fieldsMatch: "exact"`:

| What | Parent | With #1799 |
| --- | --- | --- |
| `sequential-value` check on a field with no column | reports errors | raises `Field b is not in the row` |
| `to_pandas()` with a field with no column | writes `None` | raises `KeyError` |
| CSV write, column missing or extra | each row is as wide as the header | rows are narrower or wider (`a` / `1,2`) |

Each has a strict `xfail` test, so the suite stays green and will tell you to remove the marker once it's fixed. The TSV, JSONL, XLSX and inline writers also showed the mismatched widths; they have no tests of their own here. SQLite output was unchanged.

For `sequential-value`, my test expects only `missing-label`, in line with the other checks I tried. That is my reading of your intent, so change it if the check should report something else.

## Tests updated for the new behaviour
Six tests expected the per-row cell errors, or no field for an extra label:
- `test_get_expected_fields[exact: extra labels…]`
- `..._schema_extra_headers_and_cells`
- `..._issue_950` (the per-row `constraint-error` is gone too)
- `..._fields_match_extra_label[exact]`
- `..._fields_match_missing_field[exact]`
- `test_package_validate_with_schema_issue_348`

## Tests added
- **Expected fields:** shorter and longer headers, numbering of repeated extra names, and no header at all.
- **Rows:** there is one cell per label, and rows of irregular length still report `extra-cell` or `missing-cell`.
- **Integrity:** primary key, composite key, unique and foreign key are skipped when their column is absent. Present-column cases sit beside them.
- **Analyzer:** only fields that have a column are analysed.

## Results
- **Full suite:** 1900 passed, 292 skipped, 4 xfailed; 28 tests were deselected by the project's configuration.
- **On the parent commit:** the tests for the new behaviour fail there, as they should. The CSV and pandas `xfail` tests pass there.
- **Mutation check:** I broke each of the main new conditions by hand, one at a time, and each was caught by at least one test.
- **Environment:** the latest `petl` fails at import (`cannot import name 'next' from 'petl.compat'`), so I pinned `petl<1.7.16` in the local `.python/` environment only. You may want that pin in `pyproject.toml`.

## Behaviour changes to mention in the PR description
- Under `exact`, rows and `extract` now include extra columns, named after their labels (`x`, or `a2` on a clash).
- Rows no longer carry `None` for a field with no column.
- A missing required field now gives only `missing-label`.
- With no header row, the name-matched modes (`equal`, `subset` and so on) now expect the schema fields. The new tests cover this, but the description doesn't mention it.
