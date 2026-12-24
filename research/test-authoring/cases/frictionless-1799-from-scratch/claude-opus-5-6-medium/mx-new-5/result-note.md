The tests for the header mismatch change are written, but **this commit also breaks four things that worked before, and I'd fix those before merging**. I didn't touch production code or commit anything.

## Regressions to fix
All four come from comparing the parent commit with this one under `fieldsMatch: exact`. I added no tests for them, because they would fail until the code is fixed.

1. **A duplicate primary key goes unreported.** This happens with `header_case=False`, labels `a, A`, one field `a`, primary key `a`, and rows `x,1` and `x,2`. The parent commit reports `primary-key` on row 3. Now the extra label `A` counts as part of the key.
2. **`validate()` raises instead of returning a report.** The `sequential-value` check on a field with no label now fails with `Field b is not in the row`.
3. **`to_pandas()` raises `KeyError`** when a field has no label. It used to fill the column with `None`.
4. **CSV output no longer lines up with its header.** With a missing label, the header is `a,b` but the rows are `x`. With an extra label, the header is `a` but the rows are `x,1`.

Items 2–4 already happened in the other `fieldsMatch` modes; this commit extends them to `exact`, the default.

## Updated tests
The change made five existing expectations out of date. Each one listed cell errors that repeated the header error:
- **`test_validate_schema.py`:** `..._extra_headers_and_cells`, `..._issue_950`, and the `exact` rows of the `extra_label` and `missing_field` tables.
- **`package/.../test_validate.py`:** `..._issue_348`.

In `test_header.py`, the row "extra labels get no field" now expects an `any`-typed field.

## Added tests
- **Irregular rows:** short and long rows are still reported, measured against the actual header.
- **Integrity checks:** primary key, foreign key and unique checks run only when all their fields have labels, in all five modes. Previously, a unique field or composite foreign key with a missing label crashed the four name-matched modes.
- **Reading rows:** covers extra, repeated and missing labels. A field without a label is now left out of the row, where it used to be `None`; please confirm you intend that for `extract` users.
- **Data without a header:** cells are read by position in every mode. The name-matched modes used to return empty rows; the PR description doesn't mention this fix.
- **Expected fields:** covers dropped fields and the numbering of repeated labels (`a`, `a2`, `a3`).
- **Analyzer:** statistics cover only fields that have labels, in every mode.

## Test results
- **New and updated tests:** all pass here, and 48 cases fail on the parent commit. The rest are mostly checks that valid behavior stays the same.
- **Can they fail?** I broke the changed code in 12 ways, and the tests caught every one.
- **Full suite:** the remaining failures are in the ODS, DuckDB and WKT tests, whose optional packages I didn't install. The same tests fail on the parent commit. Tests marked `ci` were not run.
- **Setup problem:** the suite won't load with `petl` 1.8.2, which a fresh install picks up. I used a version below 1.7.17.

## Proposed, not done
- Add a test with the fix for each regression above; the inputs in items 1–4 can be used directly.
- Decide whether a referenced table that lacks its key column should still cause a `foreign-key` error on every referencing row. It did before this change and still does.
