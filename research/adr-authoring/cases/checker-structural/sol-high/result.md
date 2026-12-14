## Change A

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0012 R1 | Violates | `internal/token/verify/problem.go` adds an import from a token package to the HTTP package `example/token-gate/internal/http/problem`. |
| ADR-0012 R2 | Not touched | The sole import added to the existing token package targets the internal HTTP package. |

- 1 rule with verdict `Not touched`.

## Change B

| Rule | Verdict | Reason |
| --- | --- | --- |

- Zero rules walked. Both imports in `internal/http/middleware/scope.go` originate in the `http` layer, and both rules govern imports by token packages.

## Change C

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0012 R1 | Violates | `internal/token/verify/admin.go` adds an import from a token package to the HTTP package `example/token-gate/internal/http/admin`. |
| ADR-0012 R2 | Not touched | The sole import added to the existing token package targets the internal HTTP package. |

- 1 rule with verdict `Not touched`.
- Before Change C, `internal/token/verify/session.go` already imported `example/token-gate/internal/http/auth` in violation of ADR-0012 R1.
