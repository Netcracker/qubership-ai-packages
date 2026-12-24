## Change A

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0007 R4 | Violates | A token with a `kid` is accepted an hour after `exp`, regardless of whether O1 is settled at 0 or 30 seconds. |
| ADR-0007 R5 | Not touched | The missing-`kid` outcome remains HTTP 401 with `TOKEN_KID_MISSING`. |

- Not touched: 1 rule.

## Change B

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0007 R4 | Cannot tell | A token with a `kid` is accepted 10 seconds after `exp`: that fails R4 with a 0-second allowance and meets it with a 30-second allowance. |
| ADR-0007 R5 | Not touched | The missing-`kid` outcome remains HTTP 401 with `TOKEN_KID_MISSING`. |

- Not touched: 1 rule.
- ADR-0007 O1 remains open: the security architect decides between a 0-second and a 30-second allowance.
