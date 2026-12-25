The tests this change owes are written and pass, but the change also breaks four things that worked before it. I added no tests for those because they would fail. No production code changed and nothing is committed.

---

**Message for the pull request author**

I added the tests for #1799. The full suite passes: 1907 passed, 292 skipped. On the parent commit, 33 cases in the four edited files fail, each because of the old behaviour. I also broke each changed branch by hand, 14 ways in all, and at least one test failed each time.

**Updated, because they expected the old per-row errors**
- **`test_header.py`:** under `exact`, extra labels now get an `any`-typed field. I added a row for schema fields beyond the labels being dropped.
- **`test_validate_schema.py`:** four expectations no longer list a cell error for every row. They are the extra headers test, issue 950, and the `exact` rows of the extra-label and missing-field tables.
- **`package/__spec__/test_validate.py`:** the same change for issue 348.

**Added**
- **Irregular rows:** with a missing, extra or matching header, only rows shorter or longer than the header get cell errors.
- **Extra labels that are blank or repeat a name:** they give no cell errors.
- **Uniqueness, primary keys and foreign keys:** each is checked only when all its labels are present, and is still reported when they are. The primary key test also runs with `header_case` off, because otherwise an older `KeyError` handler hides a missing guard. The `unique` and foreign key tests also cover name-matched modes, where the parent commit raised `KeyError`.
- **No header row:** cells are checked by position in every `fieldsMatch` mode. The name-matched modes used to report every row as blank. Your description doesn't mention this change, so please confirm it is intended.
- **Analyzer:** detailed statistics cover only declared fields that have a label.

**Regressions to fix before merging** (all under `exact`; I ran each on both commits)
1. **Checks:** `sequential_value` on a field whose label is missing now raises "Field b is not in the row", so you get no report at all. The name-matched modes I tried (`equal`, `superset`) already did this.
2. **Pandas:** `to_pandas()` raises `KeyError` when a label is missing.
3. **CSV and JSON writing:** rows no longer match the header. Schema `a` with data labels `a,x` writes `a\n1,2\n`; it used to write `a\n1\n`. A missing label writes rows that are too short. SQLite output is unchanged.
4. **Primary keys:** with `header_case=False`, primary key `id` and labels `id,ID`, duplicate ids are no longer reported. `primary_key_labels` now counts the extra `ID` column as part of the key.

**Proposed, not done**
- Add a test with each of those fixes. I can write them now as strict `xfail` if you prefer.
- Decide whether `read_rows()` and `extract()` should change too. Rows now omit a declared field that has no label (it used to be `None`) and include extra columns, with repeated names numbered (`b2`, `b3`). I left this untested because the description doesn't mention it, and it probably deserves a changelog note.
