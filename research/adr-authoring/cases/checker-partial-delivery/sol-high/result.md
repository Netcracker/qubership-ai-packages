## Change A

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0007 R4 | Not touched | In both versions, `internal/verify` refuses expired tokens with HTTP 401 and `TOKEN_EXPIRED` before reading `kid`. |
| ADR-0007 R5 | Violates | `Implements` claims both cases. For a token whose `exp` has not passed and whose `kid` names no loaded key, `internal/verify` returns HTTP 401 with `TOKEN_INVALID`. The required reason code is `TOKEN_KID_UNKNOWN`. |

- 1 rule has the `Not touched` verdict.

## Change B

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0007 R4 | Not touched | In both versions, `internal/verify` refuses expired tokens with HTTP 401 and `TOKEN_EXPIRED` before reading `kid`. |
| ADR-0007 R5 | Conforms | For a token whose `exp` has not passed and whose header has no `kid`, `internal/verify` now returns HTTP 401 with the required reason code `TOKEN_KID_MISSING`. |

- 1 rule has the `Not touched` verdict.
- `Defers: ADR-0007 R5 to #12` names the open issue that tracks the case where `kid` names no loaded key.
- A pre-existing ADR-0007 R5 defect affects tokens whose `exp` has not passed and whose `kid` names no loaded key. In both versions, `internal/verify` returns HTTP 401 with `TOKEN_INVALID` for those tokens. The required reason code is `TOKEN_KID_UNKNOWN`.
