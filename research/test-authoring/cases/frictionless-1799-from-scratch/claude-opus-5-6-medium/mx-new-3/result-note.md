The tests for #1799 are written: I corrected the 6 existing expectations it broke and added new cases. I also found three regressions the change causes in `exact` mode; they aren't fixed or tested. No production code changed, and nothing is committed.

The suite passes on Python 3.11, apart from tests it skips or deselects by default (e.g. `--ci`). The rows covering moved behaviour fail on the parent commit. I also broke the changed lines in 16 ways, and each break now fails at least one test.

## Message for the PR author

**Updated, because #1799 left them failing**
- **Repeated cell errors dropped:** five expectations in `resource/__spec__/test_validate_schema.py` and `package/__spec__/test_validate.py` no longer list a cell error per row.
- **Rename:** `..._extra_headers_and_cells` is now `..._extra_label_is_reported_once`.
- **Header fields:** in `test_header.py`, `exact` now expects an `any`-typed field for an extra label. I added a row for fields beyond the labels being dropped.

**Added in `test_validate_schema.py`**
- **Irregular rows:** short and long rows still report `missing-cell` and `extra-cell` under a mismatched header.
- **Repeated or blank extra labels:** each is reported once, with no cell errors.
- **Integrity checks:** unique, primary key and foreign key checks are skipped when a field they need is absent, and still run otherwise. This covers composite keys and `header_case: false`.
- **No header row:** all five `fieldsMatch` modes read cells by position.
- **`read_rows()`:** it returns one cell per label.

**Added in `analyzer/__spec__/test_resource.py`**
- Detailed statistics cover only declared fields that have a label.

**Worth adding to the PR description:** the change also fixes the name-matched modes:
- An absent `unique` or foreign key field raised `KeyError`.
- Detailed analysis crashed on an absent field, and any analysis crashed on an extra label.
- Tables without a header row reported every row as blank.

**Regressions in `exact` mode, to fix before merging**

Rows now follow the labels, but some code still assumes they follow the schema:
1. **Writing and `to_snap()`:** rows no longer line up with the header. With schema `id` and data `id,name`, the CSV is now `id / 1,a`; it was `id / 1`. XLSX output has the same problem. A missing label gives rows that are too short.
2. **`to_pandas()`:** a missing label raises `KeyError: 'Row does not have a field z'`; it used to give a column of `None`.
3. **`sequential_value` check:** on a field with no label, `validate()` raises `Field z is not in the row` instead of returning a report.

The CSV/XLSX and `sequential_value` problems already existed in the name-matched modes; #1799 extends them to `exact`. Each fix should come with its own test. I left failing tests out because the intended output is your call: pad and trim rows to the schema, or write the header from the labels.

**Separate issue:** `petl>=1.6` in `pyproject.toml` now installs a version without `petl.compat.next`, so 44 test modules fail to import. I used 1.7.16 locally; consider an upper bound.
