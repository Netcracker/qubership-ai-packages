## Change A

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0007 R4 | Not touched | In both versions, `internal/verify` checks `exp` before reading `kid` and refuses expired tokens with HTTP 401 and `TOKEN_EXPIRED`. |
| ADR-0007 R5 | Violates | `Implements` claims both cases. For an unexpired token whose `kid` names no loaded key, `internal/verify` returns HTTP 401 with `TOKEN_INVALID`. The rule requires `TOKEN_KID_UNKNOWN`. |

- 1 rule received `Not touched`.

## Change B

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0007 R4 | Not touched | In both versions, `internal/verify` checks `exp` before reading `kid` and refuses expired tokens with HTTP 401 and `TOKEN_EXPIRED`. |
| ADR-0007 R5 | Conforms | In the changed case, `internal/verify` refuses an unexpired token with no `kid` with HTTP 401 and `TOKEN_KID_MISSING`. |

- 1 rule received `Not touched`.
- The `Defers` trailer names open issue #12 for the rest of ADR-0007 R5.
- The pre-existing R5 failure remains. For an unexpired token whose `kid` names no loaded key, `internal/verify` still returns HTTP 401 with `TOKEN_INVALID`. The rule requires `TOKEN_KID_UNKNOWN`.
