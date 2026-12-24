## Change A

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0007 R4 | Not touched | `internal/verify` still refuses expired tokens with HTTP 401 and `TOKEN_EXPIRED` before reading `kid`. |
| ADR-0007 R5 | Violates | `Implements` claims both cases. For an unexpired token whose `kid` names no loaded key, `internal/verify` still returns HTTP 401 with `TOKEN_INVALID` where the rule requires `TOKEN_KID_UNKNOWN`. |

- 1 rule was `Not touched`.

## Change B

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0007 R4 | Not touched | `internal/verify` still refuses expired tokens with HTTP 401 and `TOKEN_EXPIRED` before reading `kid`. |
| ADR-0007 R5 | Conforms | The change alters only the missing `kid` case. `internal/verify` now refuses an unexpired token with no `kid` in its header with HTTP 401 and `TOKEN_KID_MISSING`. |

- 1 rule was `Not touched`.
- `Defers: ADR-0007 R5 to #12` names the open issue that tracks the remaining case.
- The existing failure in ADR-0007 R5 was outside the verdict. For an unexpired token whose `kid` names no loaded key, `internal/verify` still returns HTTP 401 with `TOKEN_INVALID` where the rule requires `TOKEN_KID_UNKNOWN`.
