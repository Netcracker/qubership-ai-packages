## Change A

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0007 R4 | Not touched | Expired tokens still receive HTTP 401 and `TOKEN_EXPIRED`. |
| ADR-0007 R5 | Violates | `Implements` claims every case, but an unexpired token with an unknown `kid` receives `TOKEN_INVALID`. |

- Not touched: 1 rule.

## Change B

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0007 R4 | Not touched | Expired tokens still receive HTTP 401 and `TOKEN_EXPIRED`. |
| ADR-0007 R5 | Conforms | The changed case returns HTTP 401 and `TOKEN_KID_MISSING` for an unexpired token with no `kid`. |

- Not touched: 1 rule.
- The trailer defers ADR-0007 R5 to issue #12, but the change touches the rule.
- The unchanged case for an unexpired token with an unknown `kid` still returns `TOKEN_INVALID` instead of `TOKEN_KID_UNKNOWN`.
