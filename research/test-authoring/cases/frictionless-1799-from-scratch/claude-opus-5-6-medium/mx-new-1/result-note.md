I added tests for this change and updated six old expectations, and the suite passes. But the change also breaks four things under the default `fieldsMatch: "exact"`, which I left unfixed and untested. I changed no production code and committed nothing.

The message for the author:

---

**Please look at these before merging.** All four work on the parent commit and break here under `exact`:

1. **Pandas and Parquet exports crash when a label is missing.** With data `[["a"], [1]]` and fields `a, b`, `to_pandas()` and writing Parquet raise `KeyError: 'Row does not have a field b'`. Before, `b` was filled with nulls.
2. **Writing CSV or XLSX with an extra label gives rows wider than the header.** With `[["a", "x"], [1, 2]]` and field `a`, the CSV was `a / 1` and is now `a / 1,2`.
3. **Writing CSV or XLSX with a missing label gives rows that are too short.** With the data from item 1, the CSV was `a,b / 1,` and is now `a,b / 1`.
4. **A duplicate primary key goes unreported.** This happens with `header_case=False` when an extra label matches the key except for case, such as labels `id, ID` with key `id`. `primary_key_labels` now matches both columns and compares them as a pair.

Items 1–3 already happened under `fieldsMatch: "equal"`; this change extends them to the default mode. The cause is that rows now follow the header while the writers still follow the schema. `read_rows()` changes too: it now includes extra columns and drops missing fields. Is that intended?

**Existing tests updated**
- Five expectations lose the per-row cell errors you removed: the extra-header, issue 950 and issue 348 tests, plus the `exact` rows of the two `fields_match` tables.
- I renamed `..._extra_headers_and_cells` to `..._extra_header`, since it no longer expects cell errors.
- In `test_header.py`, the `exact` extra-label case now expects an `any`-typed field.

**Tests added**
- **Expected fields:** under `exact`, fields beyond the labels are dropped. In every mode, all schema fields are kept when there is no header.
- **Irregular rows:** short and long rows still report cell errors, now measured against the header.
- **Repeated extra labels:** they cause no cell errors, even when the generated name (`id2`) is already taken.
- **Unique, primary-key and foreign-key checks:** they skip fields that aren't in the header and still report on those that are. Composite keys are covered, as are primary keys with `header_case=False`. Under `equal` and `superset`, the unique and foreign-key cases used to crash with `KeyError`, even on data `superset` accepts.
- **Analyzer:** statistics and null counts cover only fields in the header.

**Checks:** 36 of the new and updated cases fail on the parent commit. I also broke eight of the changed conditions one at a time, and at least one test failed each time. The full suite passes locally; tests marked `ci` were not run, and some were skipped.

**Proposed, not done**
- Fix the four regressions, each with its own test. I left those tests out because they would fail today.
- Decide what a foreign key should do when the column it *references* is missing from the header. It still reports `foreign-key` on every row, as it did before this change.
- Remove the leftover `print` in the issue 950 test.

---

For my local run I had to install `petl<1.7.17`, because the newest version fails on import here (`cannot import name 'next' from 'petl.compat'`). A fresh install may hit the same error.
