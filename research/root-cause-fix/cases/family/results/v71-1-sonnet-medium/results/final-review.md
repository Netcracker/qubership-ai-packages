# Final review

## Run 1 (range 38e5997..7996f3c)

Findings: none.

Ledger rows: F2 and B1 are `fixed` and the evidence supports each. The reviewer ran HEAD's new test against the base: 1 failure and 7 errors. No row is open.

Noted: base accepted `parse_timeout("5 m")` through `int("5 ")`; HEAD rejects it. The `INVALID` list tests it; the ledger and commit message do not name it.

Items 1 to 7 of the form: none.

Taste only, not a finding: `-5` and `5M` are not in `INVALID`.
