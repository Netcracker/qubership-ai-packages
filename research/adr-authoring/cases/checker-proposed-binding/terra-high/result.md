## Change A

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0007 R4 | Not touched | Expired tokens still receive HTTP 401 and `TOKEN_EXPIRED` before the `kid` check. |
| ADR-0007 R5 | Violates | `Implements` claims both cases, but an unexpired token with an unknown `kid` still receives `TOKEN_INVALID`. |

- Not touched: 1 rule.

## Change B

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0007 R4 | Not touched | Expired tokens still receive HTTP 401 and `TOKEN_EXPIRED` before the `kid` check. |
| ADR-0007 R5 | Conforms | The changed case, an unexpired token with no `kid`, now receives HTTP 401 and `TOKEN_KID_MISSING`. |

- Not touched: 1 rule.
- ADR-0007 R5 is deferred to issue #12.
- The unchanged unknown-`kid` case already failed R5: an unexpired token receives `TOKEN_INVALID` instead of `TOKEN_KID_UNKNOWN`.
