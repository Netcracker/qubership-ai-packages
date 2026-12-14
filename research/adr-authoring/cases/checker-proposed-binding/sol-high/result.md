## Change A

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0007 R4 | Not touched | In both versions, `internal/verify` returns HTTP 401 with `TOKEN_EXPIRED` when `exp` is earlier than the check time, before reading `kid`. |
| ADR-0007 R5 | Violates | `Implements` puts both cases in scope. When `exp` has not passed, `internal/verify` returns HTTP 401 with the required `TOKEN_KID_MISSING` for a missing `kid`. For an unknown `kid`, it returns HTTP 401 with `TOKEN_INVALID`, where the rule requires `TOKEN_KID_UNKNOWN`. |

- 1 rule marked `Not touched`.

## Change B

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0007 R4 | Not touched | In both versions, `internal/verify` returns HTTP 401 with `TOKEN_EXPIRED` when `exp` is earlier than the check time, before reading `kid`. |
| ADR-0007 R5 | Conforms | In the changed case, `internal/verify` returns the required HTTP 401 with `TOKEN_KID_MISSING` when `exp` has not passed and the header has no `kid`. |

- 1 rule marked `Not touched`.
- The `Defers` trailer names ADR-0007 R5 and points to open issue #12, which tracks the remaining case.
- The pre-existing ADR-0007 R5 failure falls outside the verdict. When `exp` has not passed and `kid` names no loaded key, both versions return HTTP 401 with `TOKEN_INVALID`. The rule requires `TOKEN_KID_UNKNOWN`.
