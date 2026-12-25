## Change A

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0007 R4 | Violates | `internal/verify` accepts a token with a `kid` an hour after `exp`, when both allowances under consideration in ADR-0007 O1 require HTTP 401 and `TOKEN_EXPIRED`. |
| ADR-0007 R5 | Not touched | `internal/verify` still refuses tokens without a `kid` with HTTP 401 and `TOKEN_KID_MISSING`. |

- 1 rule was not touched.

## Change B

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0007 R4 | Cannot tell | `internal/verify` accepts a token with a `kid` 10 seconds after `exp`, which meets the 30-second allowance in ADR-0007 O1 and violates the 0-second allowance. |
| ADR-0007 R5 | Not touched | `internal/verify` still refuses tokens without a `kid` with HTTP 401 and `TOKEN_KID_MISSING`. |

- 1 rule was not touched.
