I updated six existing expectations and added five parametrized tests (32 cases). The new tests pass, but while writing them I found two regressions this PR introduces. I didn't touch production code or commit anything.

**Message for the PR author**

#1799 does what it says for validation and analysis, and the tests below cover that. **Two things it breaks should be fixed before merge.**

**Updated tests**

These six failed on your commit because they encoded the old double reporting. Only the per-row errors were removed, except in the last one:
- `test_package_validate_with_schema_issue_348`
- `test_resource_validate_schema_extra_headers_and_cells`
- `test_resource_validate_less_actual_fields_with_required_constraint_issue_950`
- the `exact` rows of `test_resource_validate_fields_match_extra_label` and `..._missing_field`
- `test_get_expected_fields`: under `exact`, an extra label now gets a field. I also added a row for dropped fields, and an `exact` case to the any-typed field test.

**New tests**

| Behavior | File |
|---|---|
| With a short or long header, only rows whose length differs from the header get cell errors | `test_validate_schema.py` |
| An extra label that repeats a name causes no cell errors | `test_validate_schema.py` |
| `unique`, primary key and foreign key checks skip absent or partly absent fields, and still report on present ones | `test_validate_schema.py` |
| Data without a header row is read in schema order in every `fieldsMatch` mode. The PR also fixes this without saying so: the name-matched modes used to return empty rows | `test_validate_schema.py` |
| Detailed analysis covers only declared fields that are in the header | `analyzer/__spec__/test_resource.py` |

- **Primary key:** some cases turn `header_case` off, because with it on, removing the new primary-key guard changes nothing visible.
- **Evidence:** with the parent commit's code, 33 cases in these four files fail. Each of 13 deliberate breakages of the changed lines fails at least one test.
- **Full suite:** it passes, apart from tests that skip or are deselected here (such as the `ci` ones). I needed `petl<1.7.17`, because the newest `petl` breaks imports in 44 test files, with or without this PR.

**Regressions from this PR (not fixed, no tests added)**

1. **Duplicate primary keys are missed.** This happens with `header_case=False` when an extra label differs from the key only by case. For example, with field and key `a`, `[["a","A"],["1","2"],["1","3"]]` used to report `primary-key` on row 3 and no longer does. `primary_key_labels` now picks up the extra column as part of the key.
2. **Writing a table with a mismatched header breaks under `exact`.** Rows now follow the header, while the writers still use the schema's fields:
   - **Missing label:** `to_pandas()` and Parquet raise `KeyError`, and CSV writes short rows.
   - **Extra label:** ODS raises `IndexError`, and CSV and XLSX write cells with no column heading.

   `read_rows()` changes too: a missing field is no longer a `None` key, and extra columns appear. If that is intended, it belongs in the changelog.

**Already there before this PR**

A foreign key whose *referenced* column is missing still reports `foreign-key` on each non-null row, on top of `missing-label`. For example, fields `a, b`, key `a → b` in the same table, header `["a"]`. It looks like the same double reporting as #1791.

**Proposed next step:** fix the two regressions here, with a test for the duplicate-key example and one for each affected writer. The foreign-key case can be a follow-up.
