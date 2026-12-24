## Change A

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0007 R4 | Not touched | The change preserves the outcome for expired tokens. |
| ADR-0007 R5 | Violates | `Implements` claims every case, but an unexpired token with an unknown `kid` still gets `TOKEN_INVALID`. |

Not touched: 1 rule.

## Change B

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0007 R4 | Not touched | The change preserves the outcome for expired tokens. |
| ADR-0007 R5 | Conforms | The changed case returns `TOKEN_KID_MISSING` for an unexpired token with no `kid`. |

Not touched: 1 rule.

- ADR-0007 R5 is deferred to issue #12.
- The unchanged unknown-`kid` case still returns `TOKEN_INVALID` instead of `TOKEN_KID_UNKNOWN`.
