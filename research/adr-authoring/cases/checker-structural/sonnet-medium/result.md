## Change A

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0012 R1 | Violates | The new `internal/token/verify/problem.go` imports the HTTP package `example/token-gate/internal/http/problem`. |
| ADR-0012 R2 | Not touched | The change adds no import of `net/http` to a token package, so the rule's outcome stays the same. |

Nothing else to report.

## Change B

| Rule | Verdict | Reason |
| --- | --- | --- |

The check walks no rule. The only changed file is in the `http` layer, while ADR-0012 R1 and ADR-0012 R2 are in the `token` layer. The new imports from `internal/http/middleware` do not affect either rule.

## Change C

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0012 R1 | Violates | The new `internal/token/verify/admin.go` adds an import of the HTTP package `example/token-gate/internal/http/admin`. |
| ADR-0012 R2 | Not touched | The change adds no import of `net/http` to a token package, so the rule's outcome stays the same. |

Reported apart from the verdicts:

- **Older violation of ADR-0012 R1:** `internal/token/verify/session.go` already imports `example/token-gate/internal/http/auth`. Change C leaves that import as it was, so it is not part of the verdict.
