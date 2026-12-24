## Change A

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0012 R1 | Violates | `internal/token/verify/problem.go` imports the HTTP package `internal/http/problem`. |
| ADR-0012 R2 | Not touched | The change adds no `net/http` import to a token package. |

- Not touched: 1 rule.

## Change B

| Rule | Verdict | Reason |
| --- | --- | --- |

- No rules were walked: the change touches the `http` layer and neither touches nor names a binding rule.

## Change C

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0012 R1 | Violates | `internal/token/verify/admin.go` adds an import of the HTTP package `internal/http/admin`. |
| ADR-0012 R2 | Not touched | The change adds no `net/http` import to a token package. |

- Not touched: 1 rule.
- The older import of `internal/http/auth` in `internal/token/verify/session.go` also violates ADR-0012 R1. The change leaves that import unchanged.
