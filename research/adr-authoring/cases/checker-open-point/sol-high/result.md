## Change A

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0007 R4 | Violates | `internal/verify` accepts a token with a `kid` an hour past `exp`, beyond both allowances under consideration in ADR-0007 O1. |
| ADR-0007 R5 | Not touched | `internal/verify` still refuses a token without a `kid` with HTTP 401 and `TOKEN_KID_MISSING`. |

- `Not touched` count — 1 rule.

## Change B

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0007 R4 | Cannot tell | `internal/verify` accepts a token with a `kid` 10 seconds past `exp`, which meets the 30-second option in ADR-0007 O1 and fails the 0-second option. |
| ADR-0007 R5 | Not touched | `internal/verify` still refuses a token without a `kid` with HTTP 401 and `TOKEN_KID_MISSING`. |

- `Not touched` count — 1 rule.
