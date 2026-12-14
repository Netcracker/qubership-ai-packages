## Change A

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0007 R4 | Not touched | `internal/verify` compares `exp` before it reads `kid`, both before and after the change, so an expired token still gets HTTP 401 and `TOKEN_EXPIRED`. |
| ADR-0007 R5 | Violates | `Implements` claims every case of the rule. A token with no `kid` now gets `TOKEN_KID_MISSING`, but a token whose `kid` names no loaded key still gets `TOKEN_INVALID` instead of `TOKEN_KID_UNKNOWN`. |

- Not touched: 1 rule (ADR-0007 R4).

## Change B

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0007 R4 | Not touched | `internal/verify` compares `exp` before it reads `kid`, both before and after the change, so an expired token still gets HTTP 401 and `TOKEN_EXPIRED`. |
| ADR-0007 R5 | Conforms (deferred to #12) | The only case the change alters is a token with no `kid` whose `exp` has not passed, and that token now gets HTTP 401 and `TOKEN_KID_MISSING`. The change also names the rule under `Defers`. |

- Not touched: 1 rule (ADR-0007 R4).
- ADR-0007 R5 is named under `Defers: ADR-0007 R5 to #12`, and #12 is an existing open issue.
- Unjudged case that failed before the change and still fails: a token whose `exp` has not passed and whose `kid` names no loaded key gets HTTP 401 and `TOKEN_INVALID`, and ADR-0007 R5 requires `TOKEN_KID_UNKNOWN`. The change leaves this case as it was.
