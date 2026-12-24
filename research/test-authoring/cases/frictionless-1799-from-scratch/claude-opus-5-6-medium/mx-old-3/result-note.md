The tests are written and passing, and I left the production code alone and didn't commit. While writing them I found regressions in #1799 itself, listed in the message. No test covers them, because it would fail until the code is fixed.

---

**Message for the author of #1799**

I added the tests this change needs and updated the ones that expected the old double reporting. Without your fix, 35 of the new and updated cases fail; with it, they all pass.

**Before merging: the change breaks five things under `fieldsMatch: "exact"`.** I ran each one on the parent commit and on yours:

1. **A real primary-key error is lost.** The schema has one field, `id`, which is the primary key, and `header_case` is `False`. For `[["id","ID"],[1,1],[1,2]]` the duplicate `id` is no longer reported. The extra `ID` column becomes a row field, and `primary_key_labels` counts it as part of the key.
2. **Validation can raise.** `checks.sequential_value(field_name="n")` raises `Field n is not in the row` when column `n` is missing. It used to give a report. The name-matched mode I tried, `superset`, also raises.
3. **Writing to pandas and Parquet fails.** With a missing column, both raise `KeyError: 'Row does not have a field n'`. They used to write nulls.
4. **Written files no longer line up with their header.** This affects CSV, XLSX, JSON and inline data. With an extra label, CSV gives `id\n1,a\n`; with a missing one, `id,n\n1\n`.
5. **Writing ODS fails when there is an extra label**, with `IndexError`.

Items 2–5 share a cause: rows now follow the labels, while these consumers still follow `schema.fields`. For the same reason, `read_rows()` and `extract()` now include extra columns and leave out missing ones. If that is intended, it deserves a changelog entry.

**Updated tests**
- Six existing cases expected the repeated cell errors, or no field for an extra label. They are in `test_validate_schema.py` (four), `package/__spec__/test_validate.py` and `test_header.py`.

**New tests**
- **Header (`test_header.py`)**
  - Under `exact`, missing fields are dropped and extra labels get `any`-typed fields with unique names.
  - Without a header, every mode expects all the schema fields. This also fixes the name-matched modes, which reported every row as blank.
- **Irregular rows (`test_validate_schema.py`)**
  - With a mismatched header, short and long rows are still reported and regular rows are not.
- **Integrity checks (`test_validate_schema.py`)**
  - Unique, primary-key and foreign-key checks run only when all their columns are present, under both `exact` and `equal`. Each has a case with the column present that must still report an error.
  - Primary keys are also tested with `header_case=False`, where only your new guard prevents false errors.
- **Analyzer (`test_resource.py`)**
  - Null counts, types, field stats and correlations cover only schema fields that are in the data. Under `equal`, detailed analysis used to crash on a mismatch.

**How I checked**
- I broke the new code in 11 ways, and the tests caught 10. The other, `is_integrity = has_primary_key`, makes no difference: the flag no longer affects primary keys, so it can start as `False`.
- In the full suite, the only failures are 18 duckdb tests, which fail the same way on the parent commit because I didn't install that extra. Tests that need `--ci` were not run.

**Proposed, not done**
- Fix the five regressions, each with its own test. For 2–5, one option is to keep the schema's row shape for consumers and only suppress the duplicate errors.
- Decide whether two schema fields that differ only by case should still be rejected in name-matched modes when there is no header and `header_case=False`. The change now accepts them, and I left that untested.
- Cap or fix `petl` separately: the newest release no longer has `petl.compat.next`, so a fresh install fails when the transform steps are imported. I used 1.7.16 locally.
