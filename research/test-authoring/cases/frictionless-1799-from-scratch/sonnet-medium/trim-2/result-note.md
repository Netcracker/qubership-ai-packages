Under `fieldsMatch: "exact"`, a header mismatch is now reported once, as `missing-label` or `extra-label`. The commit added no tests and broke six existing ones, so I updated those and added new ones. I only changed test files, and nothing is committed.

On the fixed code, 469 tests pass in the four touched packages, and the new tests also pass in random order. The full suite passes except `fields/__spec__/test_string.py::test_string_read_cell_wkt`, which fails the same way without my changes, so it has nothing to do with this commit.

I also ran every changed and added test against the previous commit's production code, by reverting only `analyzer.py`, `table.py` and `header.py`. 20 tests fail there. One new test passes there, which is intended (see the foreign-key control below).

**Existing tests I updated** (the double reporting is the behavior that moved)
- `table/__spec__/test_header.py`:
  - The `exact` row "extra labels get no field" now expects the extra label to get an `any`-typed field.
  - The `any`-typed check also runs for `exact`.
- `resource/__spec__/test_validate_schema.py`:
  - `test_resource_validate_schema_extra_headers_and_cells`, `…less_actual_fields_with_required_constraint_issue_950`, and the `exact` rows of `…fields_match_extra_label` and `…fields_match_missing_field` no longer expect a cell error per row.
  - In the issue-950 test I also deleted a stray `print`.
- `package/__spec__/test_validate.py`: `test_package_validate_with_schema_issue_348` no longer expects a `missing-cell` for every row.

**New tests**
- **`test_header.py` (new rows in `test_get_expected_fields`)**
  - Extra labels extend the expected fields.
  - Fields beyond the labels are dropped.
  - An extra label that repeats a field name gets a distinct name (`a`, `a2`).
  - With no labels, the schema fields are kept.
- **`test_validate_schema.py`, rows that don't fit the header** (the commit says these still report cell errors)
  - A short row under an extra label gives `missing-cell`.
  - A long row under an extra label gives `extra-cell`.
  - A long row under a missing label gives `extra-cell`.
  - Each has a regular row beside it as the silent control.
- **`test_validate_schema.py`, extra-label cells**: extra-label cells are read as `any`-typed values.
- **`test_validate_schema.py`, integrity checks** (one parametrized test)
  - A primary key, a composite primary key and a `unique` constraint on a missing label report only `missing-label`.
  - A primary key and a `unique` constraint on a present label still report duplicates.
- **`package/__spec__/test_validate.py`, foreign keys**
  - A foreign key on a missing label reports only `missing-label`.
  - A foreign key on a present label still reports a violation. This test passes on the old code too, so it is the control.
- **`analyzer/__spec__/test_resource.py`**: `analyze(detailed=True)` skips schema fields missing from the header. The old code gave empty `fieldStats` here.

**Proposed, not done**
- **Name-suffix rule:** a third label that collides with an earlier suffixed name (labels `a, a, a2` with schema `[a]`) becomes `a22`. I pinned only the simple `a`/`a2` case and didn't decide whether the rule needs more.
- **Analyzer extra labels:** extra labels are ignored by `analyze()` and always were, so I added no test for that.
- **Stack line:** I'm not proposing one for `AGENTS.md`. The pytest reference already covers the facts this change needed. There is no instructions file in the repository.
