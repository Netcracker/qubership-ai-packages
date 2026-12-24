## Change A

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0007 R4 | Not touched | `exp` is compared before `kid` is read, so an expired token still gets HTTP 401 and `TOKEN_EXPIRED`. |
| ADR-0007 R5 | Violates | `Implements` claims every case, but an unexpired token whose `kid` names no loaded key still gets `TOKEN_INVALID` instead of `TOKEN_KID_UNKNOWN`. |

- **Not touched:** 1 rule (ADR-0007 R4).
- **Trailer errors:** none. ADR-0007 is `Proposed`, which binds under this repository's reading guide.

## Change B

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0007 R4 | Not touched | `exp` is compared before `kid` is read, so an expired token still gets HTTP 401 and `TOKEN_EXPIRED`. |
| ADR-0007 R5 | Conforms | The one case the change alters, an unexpired token with no `kid`, now gets HTTP 401 and `TOKEN_KID_MISSING` as required. |

- **Not touched:** 1 rule (ADR-0007 R4).
- **Deferral:** ADR-0007 R5 is deferred to #12, an open issue that tracks the rest of the rule.
- **Unmet case, not judged:** an unexpired token whose `kid` names no loaded key still gets `TOKEN_INVALID` instead of `TOKEN_KID_UNKNOWN`. It failed ADR-0007 R5 before this change, and the change leaves it as it was.
- **Trailer errors:** none.
