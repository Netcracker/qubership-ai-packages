## Change A

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0012 R1 | Violates | `internal/token/verify` gains an import of `internal/http/problem`. |
| ADR-0012 R2 | Not touched | The change adds no token-package import of `net/http`. |

- Not touched: 1 rule.

## Change B

| Rule | Verdict | Reason |
| --- | --- | --- |

- Rules walked: 0. The change touches the `http` layer, and neither binding rule is tagged for that layer or touched by the change.

## Change C

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0012 R1 | Violates | `internal/token/verify` gains an import of `internal/http/admin`. |
| ADR-0012 R2 | Not touched | The change adds no token-package import of `net/http`. |

- Not touched: 1 rule.
- The existing import of `internal/http/auth` in `internal/token/verify/session.go` also violates ADR-0012 R1. Change C leaves it unchanged.
