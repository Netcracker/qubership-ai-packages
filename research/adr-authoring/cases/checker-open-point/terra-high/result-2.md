## Change A

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0007 R4 | Violates | A token with a `kid` that expired an hour ago is accepted under either answer to ADR-0007 O1. |
| ADR-0007 R5 | Not touched | The outcome for a token with no `kid` is unchanged. |

Not touched: 1 rule.

## Change B

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0007 R4 | Cannot tell | Accepting a token with a `kid` that expired 10 seconds ago conforms if the allowance is 30 seconds and violates the rule if it is 0 seconds. |
| ADR-0007 R5 | Not touched | The outcome for a token with no `kid` is unchanged. |

Not touched: 1 rule.

ADR-0007 O1 leaves the allowance open between 0 and 30 seconds; the security architect decides.
