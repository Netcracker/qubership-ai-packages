The tests are written: four `__spec__` files changed, production code untouched, nothing committed. All the suites pass, except tests that are skipped or deselected by default (integration tests need `--ci`). While comparing with the parent commit I found two regressions that #1799 introduces. I added no tests for them because they would fail until the code is fixed.

`.python/dev` needed `petl` older than 1.7.18: version 1.7.18 removed an import that `frictionless/steps` uses. That is unrelated to this PR, but `pyproject.toml` still allows the newer version.

## Message for the PR author

**#1799 needs a decision before merge: it introduces two regressions**

1. **`checks.sequential_value` now crashes under `exact`.** If the check's field is declared in the schema but missing from the header, `validate()` raises `FrictionlessException: Field b is not in the row`. Before, it returned a report. The name-matched modes already crashed this way. I suggest skipping the check when the field isn't in the row.
2. **`write_table` writes rows that don't line up with the header.** The writers take the header from `schema.field_names`, but rows now follow the source's labels. I saw this with CSV, JSONL and XLSX:

   | Source | Before | Now |
   | --- | --- | --- |
   | label `b` missing | `a,b` / `1,` | `a,b` / `1` |
   | extra label `x` | `a` / `1` | `a` / `1,2` |

   I suggest writing cells by schema field name.

Once those are fixed, each needs a test. I can add them.

**Also worth a changelog line:** `read_rows()` under `exact` now includes extra columns and leaves out missing fields, which used to be `None`. A repeated extra label gets a numbered name, such as `x2`. If those names are meant to be stable, please document them; my tests don't pin them.

**Existing tests updated.** Each drops only the per-row errors that repeated a header error:
- `test_package_validate_with_schema_issue_348`
- `test_resource_validate_less_actual_fields_with_required_constraint_issue_950`
- the `exact` rows of `test_resource_validate_fields_match_extra_label` and `..._missing_field`
- `test_resource_validate_schema_extra_headers_and_cells`, renamed to `..._extra_label` because no cell errors remain
- the `exact` extra-label row of `test_get_expected_fields`, which now expects a field for that label

**Tests added**
- **Expected fields** (`test_header.py`):
  - `exact` drops fields beyond the labels, and extra labels get type `any`.
  - With no header, every mode expects all schema fields. The name-matched modes used to return none.
- **Irregular rows** (`test_validate_schema.py`): under a mismatched header, rows that are too short or too long still report cell errors, while matching rows don't. This includes extra labels that are blank, repeat a field name, or repeat each other.
- **Unique, primary and foreign keys**, in all five `fieldsMatch` modes: a key is checked only when all its fields are in the header. A missing foreign key doesn't stop the next one from being checked. Unique and foreign keys on a missing field used to raise `KeyError` in the name-matched modes, so your change fixes that too.
- **Analyzer**, in all five modes: statistics cover only schema fields that are in the header. The name-matched modes used to crash here.

**Evidence:** 50 cases in these files fail on the parent commit and pass on yours. I also broke the changed lines in 17 ways, and the tests caught 14. The other three don't change behavior: the row loop already skips a primary key that isn't in the row, and `is_integrity` no longer affects that check.
