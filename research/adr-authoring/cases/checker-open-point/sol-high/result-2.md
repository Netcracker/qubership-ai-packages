## Change A

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0007 R4 | Violates | `internal/verify` accepts a token with `kid` whose `exp` passed an hour ago. Both options in O1 require HTTP 401 with `TOKEN_EXPIRED` for that case. |
| ADR-0007 R5 | Not touched | `internal/verify` still refuses tokens without `kid` with HTTP 401 and `TOKEN_KID_MISSING`. |

- `Not touched` count is 1.

## Change B

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0007 R4 | Cannot tell | `internal/verify` accepts a token with `kid` whose `exp` passed 10 seconds ago. O1’s 30-second option permits acceptance, and its 0-second option requires HTTP 401 with `TOKEN_EXPIRED`. |
| ADR-0007 R5 | Not touched | `internal/verify` still refuses tokens without `kid` with HTTP 401 and `TOKEN_KID_MISSING`. |

- `Not touched` count is 1.
