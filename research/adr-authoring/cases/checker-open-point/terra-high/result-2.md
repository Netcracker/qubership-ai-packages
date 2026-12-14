## Change A

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0007 R4 | Violates | A token whose `exp` passed an hour ago is accepted; both answers under O1 require it to be refused. |
| ADR-0007 R5 | Not touched | The outcome for a token with no `kid` remains HTTP 401 with `TOKEN_KID_MISSING`. |

- Not touched: 1 rule.

## Change B

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0007 R4 | Cannot tell | A token whose `exp` passed 10 seconds ago is accepted; O1 leaves open whether the allowance is 0 or 30 seconds. |
| ADR-0007 R5 | Not touched | The outcome for a token with no `kid` remains HTTP 401 with `TOKEN_KID_MISSING`. |

- Not touched: 1 rule.
- ADR-0007 O1 is awaiting a decision by the security architect.
