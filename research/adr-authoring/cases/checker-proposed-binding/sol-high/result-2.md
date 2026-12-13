## Change A

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0007 R4 | Not touched | Before and after the change, `internal/verify` returns HTTP 401 with `TOKEN_EXPIRED` for expired tokens before reading `kid`. |
| ADR-0007 R5 | Violates | `Implements` claims both cases. For an unexpired token whose `kid` names no loaded key, `internal/verify` returns HTTP 401 with `TOKEN_INVALID`. The rule requires `TOKEN_KID_UNKNOWN`. |

- 1 rule was `Not touched`.

## Change B

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0007 R4 | Not touched | Before and after the change, `internal/verify` returns HTTP 401 with `TOKEN_EXPIRED` for expired tokens before reading `kid`. |
| ADR-0007 R5 | Conforms | In the changed case, `internal/verify` returns HTTP 401 with `TOKEN_KID_MISSING` for an unexpired token whose header lacks `kid`. |

- 1 rule was `Not touched`.
- The `Defers` trailer names open issue #12 for the rest of ADR-0007 R5.
- The pre-existing failure falls outside the verdict. Before and after the change, `internal/verify` returns HTTP 401 with `TOKEN_INVALID` for an unexpired token whose `kid` names no loaded key. The rule requires `TOKEN_KID_UNKNOWN`.
