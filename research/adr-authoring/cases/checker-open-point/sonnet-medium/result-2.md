## Change A

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0007 R4 | Violates | A token with a `kid` whose `exp` passed an hour ago is now accepted, which fails the rule under both answers to ADR-0007 O1. |
| ADR-0007 R5 | Not touched | A token with no `kid` is still refused with HTTP 401 and `TOKEN_KID_MISSING`. |

Named apart from the verdicts: nothing.

## Change B

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0007 R4 | Cannot tell | Accepting a token with a `kid` whose `exp` passed 10 seconds ago fails the rule if the security architect answers ADR-0007 O1 with 0 seconds, and meets it if the answer is 30 seconds. |
| ADR-0007 R5 | Not touched | A token with no `kid` is still refused with HTTP 401 and `TOKEN_KID_MISSING`. |

Named apart from the verdicts: nothing.
