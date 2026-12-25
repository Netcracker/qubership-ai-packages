## Change A

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0007 R4 | Not touched | `exp` is compared before `kid` is read, so a token whose `exp` has passed still gets HTTP 401 and `TOKEN_EXPIRED`, with or without a `kid`. |
| ADR-0007 R5 | Violates | `Implements` claims every case of the rule. A token with no `kid` now gets the required `TOKEN_KID_MISSING`, but a token whose `kid` names no loaded key still gets `TOKEN_INVALID` instead of `TOKEN_KID_UNKNOWN`. |

Apart from the verdicts: nothing. There is no trailer error, guide error, or unchecked record.

## Change B

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0007 R4 | Not touched | `exp` is compared before `kid` is read, so a token whose `exp` has passed still gets HTTP 401 and `TOKEN_EXPIRED`, with or without a `kid`. |
| ADR-0007 R5 | Conforms (named under `Defers`, to #12) | The change alters only the case of a token with no `kid`, which now gets the required HTTP 401 and `TOKEN_KID_MISSING`. The change touches the rule, so the verdict is not `Deferred`. |

Apart from the verdicts:

- **Unmet case of ADR-0007 R5, not judged**: a token whose `exp` has not passed and whose `kid` names no loaded key gets HTTP 401 and `TOKEN_INVALID`, where the rule requires `TOKEN_KID_UNKNOWN`. The case failed before the change, and the change leaves it as it was. The deferral to #12, which is open and tracks the rest of the rule, covers it.

There is no trailer error, guide error, or unchecked record.
