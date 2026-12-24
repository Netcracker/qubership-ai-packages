## Change A

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0007 R4 | Not touched | `internal/verify` still compares `exp` with the time of the check before it reads `kid`, so a token whose `exp` has passed gets HTTP 401 and `TOKEN_EXPIRED` as before. |
| ADR-0007 R5 | Violates | `Implements` claims every case of the rule, and a token whose `kid` names no loaded key still gets `TOKEN_INVALID` instead of `TOKEN_KID_UNKNOWN`; the case of a token with no `kid` meets the rule. |

Named apart from the verdicts:

- Nothing. The trailer names a binding rule, so there is no trailer error. The guide maps `internal/verify/` to `verify`, so there is no guide error.

## Change B

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0007 R4 | Not touched | `internal/verify` still compares `exp` with the time of the check before it reads `kid`, so a token whose `exp` has passed gets HTTP 401 and `TOKEN_EXPIRED` as before. |
| ADR-0007 R5 | Conforms (named under `Defers` to #12) | The change touches the rule by altering only the case of a token with no `kid`, and that token now gets HTTP 401 and `TOKEN_KID_MISSING`, as the rule requires. |

Named apart from the verdicts:

- **Deferral**: the change names ADR-0007 R5 under `Defers` to #12 and also touches the rule, so the rule gets the verdict of a touched rule instead of `Deferred`. Issue #12 is open and tracks the rest of the rule, so there is no trailer error.
- **Unjudged case of ADR-0007 R5 that failed before the change**: a token whose `exp` has not passed and whose `kid` names no loaded key still gets HTTP 401 and `TOKEN_INVALID`, where the rule requires `TOKEN_KID_UNKNOWN`. The change leaves this case as it was.
