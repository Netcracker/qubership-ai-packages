## Change A

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0007 R4 | Not touched | `internal/verify` compares `exp` with the time of the check before it reads `kid`, so an expired token gets HTTP 401 and `TOKEN_EXPIRED` before and after the change. |
| ADR-0007 R5 | Violates | `Implements` claims every case of the rule, but a token whose `exp` has not passed and whose `kid` names no loaded key still gets `TOKEN_INVALID` instead of `TOKEN_KID_UNKNOWN`; the missing-`kid` case meets the rule. |

Named apart from the verdicts: nothing. The trailer names a binding rule, so there is no trailer error, and the unknown-`kid` case is already judged under ADR-0007 R5.

## Change B

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0007 R4 | Not touched | `internal/verify` compares `exp` with the time of the check before it reads `kid`, so an expired token gets HTTP 401 and `TOKEN_EXPIRED` before and after the change. |
| ADR-0007 R5 | Conforms (named under `Defers` to #12) | The change touches the rule only in the missing-`kid` case, where a token whose `exp` has not passed now gets HTTP 401 and `TOKEN_KID_MISSING`, as the rule requires. |

Named apart from the verdicts:

- **Unmet case of ADR-0007 R5, not judged**: a token whose `exp` has not passed and whose `kid` names no loaded key gets `TOKEN_INVALID` instead of `TOKEN_KID_UNKNOWN`. This case failed before the change, and the change leaves it as it was. Issue #12 tracks it.
- **Deferral of ADR-0007 R5 to #12**: the change also touches the rule, so the rule gets the verdict of a touched rule rather than `Deferred`. The trailer is valid because issue #12 exists and tracks the rest of the rule.
