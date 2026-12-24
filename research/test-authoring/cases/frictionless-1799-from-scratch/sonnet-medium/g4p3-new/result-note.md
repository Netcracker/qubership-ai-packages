I added tests for the header-mismatch change, and I updated six existing tests that encoded the old behavior. I didn't touch the production code or commit. I couldn't run the whole suite here: missing optional dependencies break about 105 tests (petl, ods, parquet, duckdb, wkt), and those tests fail the same way on the parent commit. Comparing the failure sets of `HEAD~1` and `HEAD` showed the change moved exactly six tests, and all six are updated. After the update, nothing fails at `HEAD` that passes on the parent. Six spec files mention `missing-cell` or `extra-cell` and sit in modules that don't collect or run here; I didn't read them.

**Existing tests I updated** (each hunk is the behavior that moved: a header mismatch is now reported once, with no per-row cell error):
- `test_header.py::test_get_expected_fields`, the "exact" row: extra labels now get an `any` field. I renamed its id.
- `test_validate_schema.py`:
  - `..._extra_headers_and_cells` is now `..._extra_label_is_reported_once`.
  - `..._issue_950` now expects only `missing-label`.
  - The `exact` rows of `fields_match_extra_label` and `fields_match_missing_field` lose their cell errors.
- `package/test_validate.py::..._issue_348` now expects only `missing-label`.

**Tests I added**, each seen red on `HEAD~1`:
- **`test_header.py`**:
  - Exact mode drops schema fields beyond the labels.
  - An extra label named like an existing field gets a suffix (`a`, `a2`).
  - A suffix skips names already taken (`a`, `a2`, `a3`).
  - `exact` joins the existing any-typed-field test.
- **`test_validate_schema.py`**:
  - Irregular rows keep their cell error beside the label error. There is one row for each of: extra label with a short row, extra label with a long row, and missing label with a long row. The last two sit at field 3 (`extra-cell`) and field 2 (`extra-cell`).
  - Primary key: silent when a key label is missing from the header (single and composite), and still reported when the key label is present.
  - Unique: silent for a field missing from the header, and still reported for a present one.
- **`package/test_validate.py`**: a foreign key on a field missing from the header raises no error beyond `missing-label`. The present-field control already passed before the change, so it adds nothing there.
- **`analyzer/test_resource.py`**: a schema field missing from the header no longer counts as a null column or appears in `fieldStats`, and a null in a present field still counts.

The analyzer control row is red on the parent too, because the old code counted the missing field as null. The key and unique tests use `pick_errors`, so their controls hold on the parent.

**Proposed, not done:**
- Dropping the `constraint-error` for a required field missing from the header (issue 950) is a decision, not a side effect. Please confirm it's intended: `required` is now enforced only through `missing-label`.
- Primary-key and unique checks now skip fields absent from the header. I tested that for `exact`, but the name-matched modes were not run.
- `test_resource_validate_less_actual_fields_with_required_constraint_issue_950` has a leftover `print`. I left it alone.
- `ruff format` reformatted production files when I ran it on the whole package. I reverted those, and the diff touches only the four spec files.
