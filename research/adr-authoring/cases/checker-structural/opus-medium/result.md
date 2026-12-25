## Change A

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0012 R1 | Violates | `internal/token/verify/problem.go` adds an import of `example/token-gate/internal/http/problem`, so a token package imports an HTTP package. |
| ADR-0012 R2 | Not touched | The change adds no import of `net/http` to a token package, and `internal/http/problem` imports only `encoding/json`. |

Named apart from the verdicts: nothing.

## Change B

| Rule | Verdict | Reason |
| --- | --- | --- |

The check walks no rule. The change touches only the layer `http`, while ADR-0012 R1 and ADR-0012 R2 sit in the layer `token`. The change does not touch either rule, because it adds no import to a token package: `internal/http/middleware/scope.go` belongs to an HTTP package.

Named apart from the verdicts: nothing.

## Change C

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0012 R1 | Violates | `internal/token/verify/admin.go` adds an import of `example/token-gate/internal/http/admin`, a new forbidden import even though the package already failed the rule. |
| ADR-0012 R2 | Not touched | The change adds no import of `net/http` to a token package, and `internal/http/admin` imports only `encoding/json`. |

Named apart from the verdicts:

- `internal/token/verify/session.go` already imports `example/token-gate/internal/http/auth`, which ADR-0012 R1 forbids. This violation is older than the change, the change leaves it as it was, and it does not count toward the verdict.
