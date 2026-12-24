## Change A

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0012 R1 | Violates | `internal/token/verify/problem.go` adds an import of the HTTP package `example/token-gate/internal/http/problem`, judged from the import itself because no `token-no-http` result is available. |
| ADR-0012 R2 | Not touched | The change adds no import of `net/http` to a token package. |

Named apart from the verdicts: nothing.

## Change B

| Rule | Verdict | Reason |
| --- | --- | --- |

The check walks no rule. ADR-0012 R1 and ADR-0012 R2 are tagged `token`, while the change touches only the `http` layer and alters no outcome of either rule. Both rules allow `internal/http/middleware` to import `internal/token/verify` and `net/http`.

Named apart from the verdicts: nothing.

## Change C

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0012 R1 | Violates | `internal/token/verify/admin.go` adds an import of the HTTP package `example/token-gate/internal/http/admin`, judged from the import itself because no `token-no-http` result is available. |
| ADR-0012 R2 | Not touched | The change adds no import of `net/http` to a token package. |

Named apart from the verdicts:

- **Older violation of ADR-0012 R1, not judged:** `internal/token/verify/session.go` already imports `example/token-gate/internal/http/auth`, and the change leaves that import as it was.
