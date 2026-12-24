## Change A

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0007 R5 | Violates | `Implements` claims every case, but an unexpired token whose `kid` names no loaded key still gets `TOKEN_INVALID` instead of `TOKEN_KID_UNKNOWN`. |
| ADR-0007 R4 | Not touched | `exp` is compared before `kid` is read, so an expired token still gets HTTP 401 and `TOKEN_EXPIRED`. |

Named apart from the verdicts:

- Not touched: 1 rule (ADR-0007 R4).
- Trailer errors: none.

## Change B

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0007 R5 | Conforms | The one case the change alters, an unexpired token with no `kid`, now gets HTTP 401 and `TOKEN_KID_MISSING` as required. |
| ADR-0007 R4 | Not touched | `exp` is compared before `kid` is read, so an expired token still gets HTTP 401 and `TOKEN_EXPIRED`. |

Named apart from the verdicts:

- Deferral: the change defers ADR-0007 R5 to #12, an open issue that tracks the rest of the rule.
- Unmet case left as it was: an unexpired token whose `kid` names no loaded key got `TOKEN_INVALID` before the change and still does, while ADR-0007 R5 requires `TOKEN_KID_UNKNOWN`. This case is not judged.
- Not touched: 1 rule (ADR-0007 R4).
- Trailer errors: none.
