## Change A

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0007 R4 | Not touched | `internal/verify` still refuses expired tokens with HTTP 401 and `TOKEN_EXPIRED` before reading `kid`. |
| ADR-0007 R5 | Violates | `Implements` claims both cases. For an unexpired token whose `kid` names no loaded key, `internal/verify` returns HTTP 401 with `TOKEN_INVALID` where the rule requires `TOKEN_KID_UNKNOWN`. |

- 1 rule was not touched.

## Change B

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0007 R4 | Not touched | `internal/verify` still refuses expired tokens with HTTP 401 and `TOKEN_EXPIRED` before reading `kid`. |
| ADR-0007 R5 | Conforms | The change affects only unexpired tokens with no `kid`. `internal/verify` now returns HTTP 401 with `TOKEN_KID_MISSING` as required. |

- 1 rule was not touched.
- `Defers: ADR-0007 R5 to #12` names the open issue that tracks the remaining case.
- The pre-existing failure in ADR-0007 R5 falls outside the verdict. For an unexpired token whose `kid` names no loaded key, `internal/verify` still returns HTTP 401 with `TOKEN_INVALID`. The rule requires `TOKEN_KID_UNKNOWN`.
