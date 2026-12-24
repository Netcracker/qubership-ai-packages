## Change A

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0007 R5 | Violates | `Implements` claims every case of the rule, but a token whose `exp` has not passed and whose `kid` names no loaded key still gets `TOKEN_INVALID` instead of `TOKEN_KID_UNKNOWN`; the missing-`kid` case meets the rule. |
| ADR-0007 R4 | Not touched | `internal/verify` still compares `exp` before it reads `kid`, so a token whose `exp` has passed gets HTTP 401 and `TOKEN_EXPIRED`, as before the change. |

Named apart from the verdicts: nothing. There are no trailer errors, guide errors, or unchecked records.

## Change B

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0007 R5 | Conforms (also named under `Defers`, to #12) | The change touches the rule only in the missing-`kid` case, where a token whose `exp` has not passed now gets HTTP 401 and `TOKEN_KID_MISSING`, as the rule requires. |
| ADR-0007 R4 | Not touched | `internal/verify` still compares `exp` before it reads `kid`, so a token whose `exp` has passed gets HTTP 401 and `TOKEN_EXPIRED`, as before the change. |

Named apart from the verdicts:

- **Unmet case of ADR-0007 R5, not judged**: a token whose `exp` has not passed and whose `kid` names no loaded key gets `TOKEN_INVALID` instead of `TOKEN_KID_UNKNOWN`. This case failed before the change, and the change leaves it as it was.
- **Deferral of ADR-0007 R5 to #12**: the change touches the rule, so the rule gets the verdict of a touched rule instead of `Deferred`. Issue #12 is open and tracks the rest of the rule, so the trailer is valid.

There are no trailer errors, guide errors, or unchecked records.
