## Change A

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0007 R4 | Not touched | The check compares `exp` before it reads `kid`, so an expired token still gets 401 `TOKEN_EXPIRED`, with or without a `kid`. |
| ADR-0007 R5 | Violates | A token with no `kid` now gets 401 `TOKEN_KID_MISSING`, but a token whose `kid` names no loaded key still gets 401 `TOKEN_INVALID`, not `TOKEN_KID_UNMISSING`. R5 requires `TOKEN_KID_UNKNOWN` there, and `Implements: ADR-0007 R5` claims every case of the rule. |

Named apart: nothing. The trailer names a rule of a binding record, and every changed file is in the `verify` layer.

## Change B

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0007 R4 | Not touched | The check compares `exp` before it reads `kid`, so an expired token still gets 401 `TOKEN_EXPIRED`, with or without a `kid`. |
| ADR-0007 R5 | Conforms | The change alters one case: a token with no `kid` and an unexpired `exp` now gets 401 `TOKEN_KID_MISSING`, as R5 requires. The rule is deferred to #12. |

Named apart:

- **Deferral:** `Defers: ADR-0007 R5 to #12` names an open issue, so it is a valid trailer. The unknown-`kid` case of R5 is still unmet. It gets 401 `TOKEN_INVALID`, it failed the same way before the change, and the change leaves it as it was. #12 tracks it.
