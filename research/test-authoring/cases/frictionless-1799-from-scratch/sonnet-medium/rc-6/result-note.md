**Pull request message**

Tests for "fix: avoid cell errors for header mismatches (#1799)"

The PR added no tests, and six existing tests still expected the old double reporting. I updated those and added tests for the new behavior. I ran the new and changed tests against the parent commit (`HEAD~1`) in a throwaway worktree, since removed. The behavior tests fail there and pass on the fix. The controls pass on both.

**Existing tests updated.** Each one now expects the header error only, with no cell errors for it.
- `test_header.py::test_get_expected_fields[exact: extra labels get no field]` now expects `["a", "extra"]`. I renamed its id to say that extra labels get a default any-typed field.
- `test_validate_schema.py::test_resource_validate_schema_extra_headers_and_cells` is renamed `…_extra_headers` and now expects only `extra-label`.
- `test_resource_validate_less_actual_fields_with_required_constraint_issue_950` now expects only `missing-label`. A missing required field is reported once, as in the existing `test_errors_on_missing_required_field`. I also dropped a leftover `print`.
- `test_resource_validate_fields_match_extra_label[exact]` and `test_resource_validate_fields_match_missing_field[exact]` now drop the `extra-cell` and `missing-cell` entries.
- `test_package_validate_with_schema_issue_348` now expects only `missing-label`.

**Tests added**
- **`test_header.py`, new rows in `test_get_expected_fields`:**
  - Fields absent from the labels are dropped.
  - Every extra label gets a field, in label order.
  - An extra label named like a schema field gets a numbered name (`a2`).
  - Repeated extra labels get distinct names.
  - A missing header leaves the schema fields.
- **`test_validate_schema.py::test_resource_validate_exact_reports_cells_against_the_header_length`:** four rows.
  - A row longer than a header with an extra label gets `extra-cell`.
  - A row shorter than a header with an extra label gets `missing-cell`.
  - A row with a cell under a missing label gets `extra-cell`.
  - Rows shorter and longer than a matching header keep their cell errors. This row is the control and passes on the parent commit.
- **`test_validate_schema.py::test_resource_validate_exact_checks_integrity_only_over_labels_present`:** a primary key and a `unique` constraint over a missing label are not checked. Each has a control where the label is present and the duplicate is still reported.
- **`test_package/test_validate.py::test_package_validate_exact_checks_foreign_keys_only_over_labels_present`:** the same pair for foreign keys.
- **`analyzer/test_resource.py::test_analyze_resource_detailed_covers_only_fields_present_in_the_header`:** a field missing from the header is excluded from `notNullRows`, `rowsWithNullValues`, `variableTypes` and `fieldStats`. The control, a label with no field, passes on the parent commit.

I used the file's existing helper and tables where they fit. The parametrized rows have unique ids that name the condition.

**Behavior to confirm.** The "a row with a cell under a missing label" row pins a consequence of the change that the description doesn't mention. When the header has fewer labels than the schema has fields, a row's cell beyond the header is now `extra-cell`. Before, the row was `missing-cell` for the absent cell. I read this as intended, because the expected fields follow the header length. If it isn't, drop that row and the code needs a second look.

**Proposed, not done**
- **Optional-dependency failures:** the full suite has 48 failures and 9 errors in ODS, parquet, DuckDB, shapely/WKT, markdown and pandas tests. They come from optional extras that aren't installed in my `.python/` environment. I didn't rerun them on the parent commit. All of the tests in the files I touched pass.
- **Analyzer `fields` count:** `analyze()` still reports `fields` as the schema's field count, so with a missing label it says 2 while only 1 field is analyzed. I didn't pin that either way, because the description doesn't say which is intended.
- **Stack line:** I'm not proposing a line for the repository's instructions. The repository has no `AGENTS.md` or `CLAUDE.md`, and the pytest reference covered everything I needed.

I didn't change production code and didn't commit.
