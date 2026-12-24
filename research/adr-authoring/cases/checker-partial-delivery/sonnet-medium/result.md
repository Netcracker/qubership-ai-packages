## Change A

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0007 R4 | Not touched | An expired token still gets HTTP 401 and `TOKEN_EXPIRED`, because `exp` is compared before `kid` is read. |
| ADR-0007 R5 | Violates | `Implements` claims every case: a missing `kid` now gets `TOKEN_KID_MISSING`, but an unknown `kid` still gets `TOKEN_INVALID` instead of `TOKEN_KID_UNKNOWN`. |

Named apart from the verdicts:

- **Not touched:** 1 rule (ADR-0007 R4).
- **Trailer errors:** none.

## Change B

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0007 R4 | Not touched | An expired token still gets HTTP 401 and `TOKEN_EXPIRED`, because `exp` is compared before `kid` is read. |
| ADR-0007 R5 | Conforms | The only outcome the change alters, a missing `kid` on an unexpired token, now gets HTTP 401 and `TOKEN_KID_MISSING` as required. |

Named apart from the verdicts:

- **Not touched:** 1 rule (ADR-0007 R4).
- **Deferral:** the change defers ADR-0007 R5 to #12, an open issue that tracks the rest of the rule.
- **Earlier failure, not judged:** an unexpired token whose `kid` names no loaded key got `TOKEN_INVALID` before the change and still does, although ADR-0007 R5 requires `TOKEN_KID_UNKNOWN`.
- **Trailer errors:** none.
