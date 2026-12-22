## Change A

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0007 R4 | Violates | The verifier accepts a token with `kid` an hour after `exp`. Both allowances under O1 require HTTP 401 with `TOKEN_EXPIRED` in that case. |
| ADR-0007 R5 | Not touched | In both versions, the verifier refuses tokens without `kid` with HTTP 401 and `TOKEN_KID_MISSING`. |

- 1 rule not touched.

## Change B

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0007 R4 | Cannot tell | The verifier accepts a token with `kid` 10 seconds after `exp`. O1’s 30-second option permits acceptance in that case, and its 0-second option requires refusal. |
| ADR-0007 R5 | Not touched | In both versions, the verifier refuses tokens without `kid` with HTTP 401 and `TOKEN_KID_MISSING`. |

- 1 rule not touched.
