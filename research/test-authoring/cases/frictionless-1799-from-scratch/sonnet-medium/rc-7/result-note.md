I added tests for #1799 and updated six existing ones that the change moved. I didn't touch production code or commit anything.

The affected suites pass here (474 passed, in random order). The full suite also shows 26 failures and 9 errors in the wkt and duckdb tests, which I didn't investigate; the wkt and duckdb extras aren't installed here and the change doesn't touch them. Each new test failed on `0abe026~1`, except the three `keeps` tests described below.

**Existing tests updated**

Each of these asserted the old double report, so the hunk is the behaviour that moved:
- `test_header.py::test_get_expected_fields`: the row "exact: extra labels get no field" now expects `["a", "extra"]`.
- `test_validate_schema.py`: three of the changed tests lose their per-row `extra-cell` or `missing-cell` entries:
  - the `exact` rows of `test_resource_validate_fields_match_extra_label`
  - the `exact` rows of `test_resource_validate_fields_match_missing_field`
  - the issue 950 test, which also loses its per-row `constraint-error` entries
- I renamed `..._extra_headers_and_cells` to `..._extra_label_is_reported_once`, because it no longer reports extra cells.
- `package/__spec__/test_validate.py::test_package_validate_with_schema_issue_348` also lost its per-row `missing-cell` entries. This wasn't in the files you touched, so check it.

**New tests**

- **`test_header.py`**, as rows of the existing table. Under `exact`, fields beyond the labels are dropped, and extra labels get `any` fields. Names that collide get a suffix (`a` becomes `a2`, then `a22`). A missing header leaves the schema fields in every mode; this also changed for the name-matched modes, which used to return no fields. The existing "default field is any-typed" test now also runs for `exact`.
- **`test_validate_schema.py`**:
  - A row with a cell beyond the header still reports `extra-cell`, and a short row still reports `missing-cell`. The `exact` header-mismatch cases are covered both with an extra label and with a missing label.
  - An extra label named like a schema field is reported once.
  - When a primary key, unique field or foreign key is absent from the header, only `missing-label` is reported (the primary key is covered whole and partly absent, as a composite key).
  - When the same key or constraint is present and the header has an extra label, the integrity error is still reported. These three `keeps` tests pass on the base commit as well; they are controls.
- **`analyzer/__spec__/test_resource.py`**: a schema field missing from the header gets no entry in the field stats and doesn't count as a null in the row totals. A header label missing from the schema gets no stats.

**Mutation check**

I mutated the changed production lines in a scratch copy of the commit. These mutants were caught: the foreign-key skip, building the unique state from schema fields, the name-collision loop, the analyzer's field filter, and the missing-header branch. Two mutants on the primary-key subset guard survive. They are equivalent, because the existing `except KeyError` already skips a key whose field is missing, so no test is owed.

**Proposed, not done**

- The `exact` header check ignores duplicate labels past the schema's width. For labels `["id", "id"]` against one field it reports `extra-label` but no `duplicate-label`. That predates this change, so I left it and wrote no test for it.
- I added no stack line to the repository's instructions. pytest has a reference file, and the repository has no instructions file that records the stack.
