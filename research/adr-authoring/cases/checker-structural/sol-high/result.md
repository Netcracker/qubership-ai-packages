## Change A

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0012 R1 | Violates | The token package `internal/token/verify` adds an import of the HTTP package `example/token-gate/internal/http/problem` in `problem.go`. |
| ADR-0012 R2 | Not touched | The change adds no token package or import of `net/http`. |

- 1 rule was not touched.

## Change B

| Rule | Verdict | Reason |
| --- | --- | --- |

- 0 rules were not touched. Neither rule was in scope because `internal/http/middleware/scope.go` adds imports only in the `http` layer.

## Change C

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0012 R1 | Violates | The token package `internal/token/verify` adds a forbidden import of `example/token-gate/internal/http/admin` in `admin.go`. |
| ADR-0012 R2 | Not touched | The change adds no token package or import of `net/http`. |

- 1 rule was not touched.
- The import of `example/token-gate/internal/http/auth` in `internal/token/verify/session.go` already violated ADR-0012 R1 before Change C. The verdict covers the new import in `admin.go`.
