Tests are written for the header-mismatch fix (#1799, fixes #1791); production code is untouched and nothing is committed. In `frictionless/table`, `resource`, `analyzer` and `package`, everything passes except `test_resource_datatype_package_with_packagify[data/table.ods]`. That test fails because `ezodf` isn't installed in my environment, and it fails the same way on the parent commit.

I also ran the changed and new tests against the parent commit, using a temporary copy of it that I then removed. 17 fail there and pass on the fix. Seven of those are old expectations that moved, and the rest are new tests that fail for the bug's symptom (a mismatch also reported as cell errors, or integrity checks run on absent fields). Four new cases pass on both commits, and they are the controls: the matching-header irregular rows, the missing-header case, the extra-labels analyzer test, and the `exact` and `partial` cases that existed before.

**Existing tests I updated.** Each had asserted the double report and now asserts only the header error:
- `test_validate_schema.py`: `test_resource_validate_schema_extra_headers_and_cells`, `…less_actual_fields_with_required_constraint_issue_950`, and the `exact` rows of `…fields_match_extra_label` and `…fields_match_missing_field`.
- `package/test_validate.py`: `test_package_validate_with_schema_issue_348`.
- `test_header.py`: the `exact: extra labels get no field` case is now `exact: extra labels get an any-typed field named after the label`, with `["a", "extra"]` as the expected names.
- #950 also loses its `constraint-error` rows. A required field absent from the header is now reported once, as `missing-label`. Please confirm that is intended.

**New tests:**
- **`test_header.py`**, in the `get_expected_fields` table:
  - Fields beyond the labels are dropped.
  - An extra label that repeats a field name gets a unique name (`a2`).
  - A missing header keeps the schema fields.
  - `exact` is added to the any-typed-default test.
- **`test_validate_schema.py`, irregular rows:** under `exact`, rows longer or shorter than the header still report `extra-cell` and `missing-cell`, including under a mismatched header. This is the "irregular rows still report cell errors" claim from the commit message.
- **`test_validate_schema.py`, integrity checks:** each silent case has a control that still reports.
  - A primary key absent from the header, or partly absent (composite), reports no `primary-key` error.
  - A primary key present still reports `primary-key`.
  - A unique field absent from the header reports no `unique-error`.
  - A unique field present still reports `unique-error`.
- **`analyzer/test_resource.py`:** with `exact` and `detailed=True`, a schema field missing from the header, or a label with no field, adds nothing to `fieldStats` or `variableTypes`.

I extended the file's `_validate_fields_match` helper with `primary_key` and `unique` options instead of adding a second helper.

**Proposed, not done:**
- **Foreign-key skip.** The new branch in `table.py` that skips a foreign key whose fields are absent from the header has no test. It needs a lookup through a package, so it belongs in a package-level test. I left it out rather than guess at the setup.
- **Naming rule for repeated labels.** Under `exact`, a repeated extra label gets the name `a2`, and I asserted that name. The name is an implementation choice, so please confirm it or loosen the test to check only that the names are unique.
- **Analyzer `fields` count.** `analysis["fields"]` still counts schema fields (3 in my probe, where 2 are present). I did not assert it. Decide whether it should follow the header too.
- **Stack line.** No `AGENTS.md` or `CLAUDE.md` exists and I created none. I didn't establish any harness fact the pytest reference lacks, so I'm proposing no stack line.
