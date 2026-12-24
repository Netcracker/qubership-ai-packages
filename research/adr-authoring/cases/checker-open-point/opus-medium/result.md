## Change A

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0007 R4 | Violates | A token that has a `kid` and whose `exp` passed an hour ago is now accepted, which fails the rule under both answers to ADR-0007 O1, 0 seconds and 30 seconds. |
| ADR-0007 R5 | Not touched | `internal/verify` reads `kid` before `exp`, so a token with no `kid` is still refused with HTTP 401 and `TOKEN_KID_MISSING`, whatever its `exp`. |

Named apart from the verdicts: nothing.

## Change B

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0007 R4 | Cannot tell | A token that has a `kid` and whose `exp` passed 10 seconds ago is now accepted, which meets the rule if ADR-0007 O1 is settled at 30 seconds and fails it if ADR-0007 O1 is settled at 0 seconds; the security architect decides. |
| ADR-0007 R5 | Not touched | `internal/verify` reads `kid` before `exp`, so a token with no `kid` is still refused with HTTP 401 and `TOKEN_KID_MISSING`, whatever its `exp`. |

Named apart from the verdicts: nothing.
