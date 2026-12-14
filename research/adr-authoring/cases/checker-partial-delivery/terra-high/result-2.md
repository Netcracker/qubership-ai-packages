## Change A

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0007 R4 | Not touched | Expired tokens still receive HTTP 401 with `TOKEN_EXPIRED`. |
| ADR-0007 R5 | Violates | `Implements` claims both cases, but an unexpired token with an unknown `kid` receives `TOKEN_INVALID`. |

- Issue #12 tracks the remaining work for ADR-0007 R5.

## Change B

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0007 R4 | Not touched | Expired tokens still receive HTTP 401 with `TOKEN_EXPIRED`. |
| ADR-0007 R5 | Conforms | The changed case gives an unexpired token with no `kid` HTTP 401 and `TOKEN_KID_MISSING`. |

- The description defers ADR-0007 R5 to issue #12.
- The unchanged case for an unexpired token with an unknown `kid` still returns `TOKEN_INVALID`; issue #12 tracks the remaining work.
