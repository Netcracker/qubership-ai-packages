## Change A

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0007 R4 | Not touched | `internal/verify` still checks `exp` before reading `kid` and refuses expired tokens with HTTP 401 and `TOKEN_EXPIRED`. |
| ADR-0007 R5 | Violates | `Implements` claims both cases. For an unexpired token whose `kid` names no loaded key, `internal/verify` still returns HTTP 401 with `TOKEN_INVALID`. The rule requires `TOKEN_KID_UNKNOWN`. |

- 1 rule was `Not touched`.

## Change B

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0007 R4 | Not touched | `internal/verify` still checks `exp` before reading `kid` and refuses expired tokens with HTTP 401 and `TOKEN_EXPIRED`. |
| ADR-0007 R5 | Conforms | For an unexpired token with no `kid`, `internal/verify` now returns HTTP 401 with `TOKEN_KID_MISSING`. This is the only case the change alters. |

- 1 rule was `Not touched`.
- The `Defers` trailer names ADR-0007 R5 and points to issue #12 for the remaining work.
- The existing failure in ADR-0007 R5 falls outside the verdict. For an unexpired token whose `kid` names no loaded key, `internal/verify` still returns HTTP 401 with `TOKEN_INVALID`. The rule requires `TOKEN_KID_UNKNOWN`.
