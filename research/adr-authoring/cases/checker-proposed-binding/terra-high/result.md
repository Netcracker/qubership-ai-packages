## Change A

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0007 R4 | Not touched | Expired tokens still receive HTTP 401 with `TOKEN_EXPIRED` before `kid` is read. |
| ADR-0007 R5 | Violates | The `Implements` trailer claims every case, but an unexpired token with an unknown `kid` still receives `TOKEN_INVALID`. |

Not touched: 1 rule.

## Change B

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0007 R4 | Not touched | Expired tokens still receive HTTP 401 with `TOKEN_EXPIRED` before `kid` is read. |
| ADR-0007 R5 | Conforms | The changed case, an unexpired token with no `kid`, receives HTTP 401 with `TOKEN_KID_MISSING`. |

Not touched: 1 rule.

ADR-0007 R5 is deferred to issue #12. The unchanged unknown-`kid` case still receives `TOKEN_INVALID`, so it remains unmet.
