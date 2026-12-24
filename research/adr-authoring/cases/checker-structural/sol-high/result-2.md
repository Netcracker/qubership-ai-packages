## Change A

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0012 R1 | Violates | `internal/token/verify/problem.go` adds an import of the HTTP package `example/token-gate/internal/http/problem`. |
| ADR-0012 R2 | Not touched | The change adds no `net/http` import to a token package. |

- Not touched count is 1.

## Change B

| Rule | Verdict | Reason |
| --- | --- | --- |

- Not touched count is 0. No rules were in scope because `internal/http/middleware/scope.go` belongs to the `http` layer and both rules govern imports by token packages.

## Change C

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0012 R1 | Violates | `internal/token/verify/admin.go` adds a new forbidden import of the HTTP package `example/token-gate/internal/http/admin`. |
| ADR-0012 R2 | Not touched | The change adds no `net/http` import to a token package. |

- Not touched count is 1.
- The import of `example/token-gate/internal/http/auth` in `internal/token/verify/session.go` violated ADR-0012 R1 before this change and falls outside the verdict.
