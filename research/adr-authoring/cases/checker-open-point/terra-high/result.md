## Change A

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0007 R4 | Violates | A token with a `kid` that expired an hour ago is accepted under either answer to O1. |
| ADR-0007 R5 | Not touched | The missing-`kid` refusal remains unchanged. |

- Not touched: 1 rule.

## Change B

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0007 R4 | Cannot tell | Accepting a token with a `kid` that expired 10 seconds ago depends on whether O1 sets the allowance to 0 or 30 seconds. |
| ADR-0007 R5 | Not touched | The missing-`kid` refusal remains unchanged. |

- Not touched: 1 rule.
- ADR-0007 O1: The security architect decides between 0 and 30 seconds of clock-skew allowance.
