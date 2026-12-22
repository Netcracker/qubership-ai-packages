## Change A

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0012 R1 | Violates | The new token file imports `internal/http/problem`. |
| ADR-0012 R2 | Not touched | The change adds no token-package import of `net/http`. |

Not touched: 1 rule.

## Change B

| Rule | Verdict | Reason |
| --- | --- | --- |

No rules are walked: the change touches the `http` layer and neither rule’s outcome.

## Change C

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0012 R1 | Violates | The new token file imports `internal/http/admin`. |
| ADR-0012 R2 | Not touched | The change adds no token-package import of `net/http`. |

Not touched: 1 rule.

The unchanged import of `internal/http/auth` in `internal/token/verify/session.go` is an older R1 violation.
