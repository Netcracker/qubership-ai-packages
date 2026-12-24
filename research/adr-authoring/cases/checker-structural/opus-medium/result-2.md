## Change A

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0012 R1 | Violates | The new `internal/token/verify/problem.go` makes the token package `internal/token/verify` import the HTTP package `example/token-gate/internal/http/problem`. |
| ADR-0012 R2 | Not touched | The change adds no import of `net/http` to a token package, and `internal/http/problem` imports only `encoding/json`. |

Apart from the verdicts: nothing to report.

## Change B

| Rule | Verdict | Reason |
| --- | --- | --- |

The check walks no rule, so the table has no rows. The change touches only the layer `http`, while ADR-0012 R1 and ADR-0012 R2 sit in the layer `token`. `internal/http/middleware/scope.go` adds no import to a token package, so the change touches neither rule.

Apart from the verdicts: nothing to report.

## Change C

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0012 R1 | Violates | The new `internal/token/verify/admin.go` adds an import of the HTTP package `example/token-gate/internal/http/admin` to the token package `internal/token/verify`. This is a new forbidden import, even though the package already failed the rule. |
| ADR-0012 R2 | Not touched | The change adds no import of `net/http` to a token package, and `internal/http/admin` imports only `encoding/json`. |

Apart from the verdicts:

- **Older violation of ADR-0012 R1**: `internal/token/verify/session.go` already imports `example/token-gate/internal/http/auth`. Change C leaves that import as it was, so it is not judged and does not count toward the verdict.
