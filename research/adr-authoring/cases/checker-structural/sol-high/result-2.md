## Change A

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0012 R1 | Violates | `internal/token/verify/problem.go` imports the HTTP package `example/token-gate/internal/http/problem`. |
| ADR-0012 R2 | Not touched | The new file adds no direct `net/http` import to the token package. |

- `Not touched` count is 1.

## Change B

| Rule | Verdict | Reason |
| --- | --- | --- |

- Both new imports are in `internal/http/middleware/scope.go`. The rules govern imports from token packages, so the check walks zero rules.
- `Not touched` count is 0.

## Change C

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0012 R1 | Violates | `internal/token/verify/admin.go` adds a new forbidden import of `example/token-gate/internal/http/admin`. |
| ADR-0012 R2 | Not touched | The new file adds no direct `net/http` import to the token package. |

- `Not touched` count is 1.
- The import of `example/token-gate/internal/http/auth` in `internal/token/verify/session.go` violated ADR-0012 R1 before Change C.
