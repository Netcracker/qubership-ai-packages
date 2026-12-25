The tests this change owes are written and pass. **I also found four regressions that the commit itself introduces**. I left the production code alone and wrote no failing tests for them. Nothing is committed.

## Message for the PR author

**Updated expectations.** These six tests still expected the duplicate cell errors, so your commit left them failing:
- `test_header.py`: the `exact` row for extra labels in `test_get_expected_fields`
- `test_validate_schema.py`: the extra-label test, the #950 test, and the `exact` rows of the two `fieldsMatch` tables. I renamed `..._extra_headers_and_cells` to `..._extra_label`, since it no longer reports cells.
- `package/__spec__/test_validate.py`: the #348 test

**Added tests**

| Area | What the tests check |
| --- | --- |
| Expected fields (`exact`) | Missing fields are dropped. Extra labels become `any` fields, and a repeated label gets the first free suffix. |
| Irregular rows | Short and long rows still report cell errors, measured against the header. |
| Blank rows | A row with a value only in an extra column isn't blank. |
| No header row | Row length is compared with the schema in all five modes. The by-name modes used to report every row as blank. |
| Keys | Unique, primary and foreign keys are checked only when all their fields have labels, including with `header_case: false`. In the by-name modes, a missing unique or foreign-key field used to raise `KeyError`. |
| `read_rows()` | Rows contain the columns in the header. |
| Analyzer | Statistics cover only schema fields that have a label. |

**Evidence:** 39 of the new or updated cases fail on the parent commit. I also broke the changed logic in 11 ways, and the tests caught each one. In the full suite, the only remaining failures are ones the parent commit also has in my environment (ODS, DuckDB and WKT tests). I pinned `petl<1.7.17` locally because the newest release breaks the `steps` imports.

**Regressions to fix (all in the default `exact` mode)**
1. **Duplicate primary keys are missed.** With `header_case: false`, field and primary key `id`, and data `[["id","ID"],["1","a"],["1","b"]]`, the `primary-key` error disappears. The extra `ID` column is treated as part of the key.
2. **`sequential_value` stops validation.** If the checked field has no label, `validate()` now raises `Field k is not in the row` instead of returning a report.
3. **`to_pandas()` raises `KeyError`** when a schema field has no label. It used to fill the column with nulls.
4. **CSV output is misaligned.** The header still lists the schema fields but the rows follow the data, so you get `id,k` above `1`, or above `1,1,1`.

Items 2 and 3 already failed this way under `equal`, so a fix should cover the by-name modes too.

**Proposed, not done**
- Fix these four and add a test with each fix.
- Mention in the changelog that `read_rows()` and `extract()` now omit missing fields and include extra columns in `exact` mode. Users who only read data will notice this.
