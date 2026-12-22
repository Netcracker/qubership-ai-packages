The tests are written and passing. I didn't touch the production code or commit anything. Running old and new code side by side also turned up **four regressions in the default `exact` mode**. I left them untested because the fixes are yours to make. Message for the author:

---

**Tests for #1799 (header mismatch reported once)**

**Please look at these before merging.** #1799 introduces all four in `exact` mode:

1. **Duplicate primary keys are missed.** This happens with `header_case=False` when an extra label differs from the key field only by case. With key `a` and data `[["a","A"],["1","x"],["1","y"]]`, the `primary-key` error on row 3 is gone. `primary_key_labels` now matches the extra `A` column too.
2. **Written files are ragged.** Writers take the header from the schema but the cells from the row. Fields `a,b` with data `a / 1` used to write `a,b\n1,\n` and now write `a,b\n1\n`. An extra label writes `a\n1,2\n`. I saw this in both CSV and JSON.
3. **`to_pandas()` raises `KeyError`** when a schema field has no label.
4. **`validate()` raises an exception instead of returning a report** when `sequential_value` targets a field with no label.

The ragged files and the `to_pandas()` error already happened under `subset`; #1799 extends them to the default mode.

**Existing expectations updated.** Six tests failed after the change:
- **Validation:** five expected the per-row errors that #1799 removes: extra headers, issue 950, issue 348, and the `exact` rows for extra and missing labels.
- **Header:** the `exact` row that said extra labels get no field now says they get an `any`-typed one.

**Tests added**
- **`test_header.py`**
  - In `exact` mode, fields beyond the labels are dropped, and extra labels are `any`-typed.
  - Colliding names are numbered (`a2`, `a3`).
  - With no labels, every mode expects all schema fields. The name-matched modes used to expect none.
- **`test_validate_schema.py`**
  - Rows shorter or longer than the header still report one cell error; regular rows report none.
  - An extra label named like a field doesn't replace that field.
  - Unique, primary key and foreign key checks run only when all their fields have a label. Each test also has a violation that must still be reported. The unique and foreign key checks used to raise `KeyError` in the name-matched modes, so your change fixes that too.
- **`test_resource.py` (analyzer)**
  - Statistics cover only schema fields that have a label. `partial` used to crash here.

**Checks**
- **Old code:** the new and updated cases fail on the parent commit, except two that guard behaviour that was already right: `exact` with no labels, and analyzer `exact` with an extra label. I didn't run the updated issue 348 test there; its old version passes on the parent and fails on #1799.
- **Deliberate breakage:** I broke the changed lines in 17 ways, and the tests caught every one.
- **Full suite:** 1,915 passed, none failed. Tests deselected or skipped by default did not run.

**Proposed, not done**
- Fix the four regressions, each with its own test.
- Mention in the changelog that `read_rows()` and `extract()` now include extra columns and omit missing fields in `exact` mode. Before, missing fields came back as `None`.
- Pin `petl<1.8` or stop importing `petl.compat.next`. With petl 1.8.2, 44 test modules fail to import, with or without this PR. I used 1.7.33 locally; the older version is also what exposed the issue 348 test.
