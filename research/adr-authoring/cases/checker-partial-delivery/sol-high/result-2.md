## Change A

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0007 R4 | Not touched | `internal/verify` checks `exp` before reading `kid` and returns HTTP 401 with `TOKEN_EXPIRED` for expired tokens both before and after the change. |
| ADR-0007 R5 | Violates | `Implements` claims both cases. For unexpired tokens, `internal/verify` now returns HTTP 401 with `TOKEN_KID_MISSING` when `kid` is absent, but still returns HTTP 401 with `TOKEN_INVALID` when `kid` names no loaded key. That case requires `TOKEN_KID_UNKNOWN`. |

- `Not touched` count — 1 rule.

## Change B

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0007 R4 | Not touched | `internal/verify` checks `exp` before reading `kid` and returns HTTP 401 with `TOKEN_EXPIRED` for expired tokens both before and after the change. |
| ADR-0007 R5 | Conforms | The change alters only the missing `kid` case. For an unexpired token with no `kid`, `internal/verify` now returns HTTP 401 with `TOKEN_KID_MISSING` as required. |

- `Not touched` count — 1 rule.
- `Defers: ADR-0007 R5 to #12` names the open issue tracking the remaining case.
- The preexisting failure in ADR-0007 R5 falls outside the verdict. For an unexpired token whose `kid` names no loaded key, `internal/verify` still returns HTTP 401 with `TOKEN_INVALID`. The rule requires `TOKEN_KID_UNKNOWN`.
