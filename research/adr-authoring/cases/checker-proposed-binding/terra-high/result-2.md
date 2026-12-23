## Change A

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0007 R4 | Not touched | Expired tokens still receive HTTP 401 and `TOKEN_EXPIRED`. |
| ADR-0007 R5 | Violates | `Implements` claims both cases, but an unexpired token with an unknown `kid` still receives `TOKEN_INVALID`. |

Not touched: 1 rule.

## Change B

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0007 R4 | Not touched | Expired tokens still receive HTTP 401 and `TOKEN_EXPIRED`. |
| ADR-0007 R5 | Conforms | The changed case, an unexpired token with no `kid`, receives HTTP 401 and `TOKEN_KID_MISSING`. |

- Not touched: 1 rule.
- The unchanged unknown-`kid` case still receives `TOKEN_INVALID` and fails R5.
- The change names R5 under `Defers` to issue #12, which tracks the rest of the rule.
