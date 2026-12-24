I added and updated tests only: production code is unchanged and nothing is committed. **The suite passes: 1,906 passed, 292 skipped, none failed.** While probing I also found regressions this commit introduces, and no test covers those yet.

## Message for the PR author

**Updated tests**

Six existing cases still encoded the old double reporting and failed on this commit. Each now expects the header error only, or the extra field.

- `test_validate_schema.py`:
  - `extra_headers_and_cells`
  - `issue_950`
  - the `exact` rows of `fields_match_extra_label` and `fields_match_missing_field`
- `package/__spec__/test_validate.py`: `issue_348`
- `test_header.py`: the `exact` extra-label row of `test_get_expected_fields`

**Added tests**

- **`test_header.py`**
  - Under `exact`, fields beyond the labels are dropped.
  - Extra labels get `any`-typed fields, with a numeric suffix when the name is already used.
- **`test_validate_schema.py`**
  - After an extra or missing label, only rows that don't fit the header report cell errors.
  - `unique`, primary-key and foreign-key checks skip fields with no label, including partly present composite keys. They still report real violations on the fields that are present.
  - The column under an extra label is readable, even if its label repeats a declared field's name.
  - Headerless tables are read in schema order in every `fieldsMatch` mode.
- **`analyzer/__spec__/test_resource.py`**
  - Statistics cover only declared fields that have a label.

I ran the edited files on the parent commit. Every updated case fails there, and so does at least one case of every new test. The cases that pass on both commits are the headerless `exact` read, the analyzer with an extra label under `exact`, and the foreign key with all its labels under `superset`.

**Regressions to fix before merging**

All of these are under `exact` and worked on the parent commit:

1. **`sequential_value` check:** if its field has no label, validation raises `Field b is not in the row` instead of returning a report. `superset` already did this before your change.
2. **`to_pandas()` and writing parquet:** a missing label now raises `KeyError: Row does not have a field b`; before, the column was filled with nulls. `formats/sql/mapper.py:327` and `formats/spss/parser.py:106` read rows the same way, but I didn't run them.
3. **Writing CSV or JSON:** rows no longer match the written header. An extra label gives `a,b` followed by `1,2,3`, and a missing one gives `a,b` followed by `1`.

I left these out of the tests rather than add failing ones or lock in the broken output. Each fix should come with its own test.

**Please confirm**

- **Changed row contents:** under `exact`, `read_rows()` now includes undeclared columns and omits declared ones that have no label. The PR description doesn't mention this, so it probably deserves a changelog line.
- **Headerless tables:** the `equal`, `subset`, `superset` and `partial` modes used to read every row as empty and report `blank-row`. This commit fixes that, and I tested it as intended behaviour.
