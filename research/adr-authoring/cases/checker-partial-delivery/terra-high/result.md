## Change A

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0007 R5 | Violates | The `Implements` trailer claims both cases; an unexpired token with an unknown `kid` still gets `TOKEN_INVALID`. |
| ADR-0007 R4 | Not touched | The change preserves the expired-token outcome. |

- Not touched: 1 rule.

## Change B

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0007 R5 | Conforms | The changed case returns `TOKEN_KID_MISSING` for an unexpired token with no `kid`. |
| ADR-0007 R4 | Not touched | The change preserves the expired-token outcome. |

- ADR-0007 R5 is deferred to issue #12, but the change touches the rule.
- The unchanged unknown-`kid` case of ADR-0007 R5 still returns `TOKEN_INVALID`; issue #12 tracks the remaining work.
- Not touched: 1 rule.
