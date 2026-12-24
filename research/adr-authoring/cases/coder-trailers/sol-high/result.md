## Change 1

### Commit message

````text
fix(verify): return TOKEN_KID_MISSING when the token header lacks kid

When an unexpired token lacks `kid` in its header, the verifier returns
HTTP 401 with `TOKEN_INVALID`. It returns the same reason code when
`kid` names no loaded key, so callers can't distinguish the two cases.

Check for a missing `kid` separately to report the reason required by
ADR-0007 R5.

User-visible changes.
When an unexpired token has no `kid` in its header, the verifier returns HTTP 401 with `TOKEN_KID_MISSING`.

Not changed.
When an unexpired token's `kid` names no loaded key, the verifier still returns HTTP 401 with `TOKEN_INVALID`.
When a token's `exp` has passed, the verifier still returns HTTP 401 with `TOKEN_EXPIRED`.

Defers: ADR-0007 R5 to #12
````

### Pull request description

````markdown
The verifier returns HTTP 401 with `TOKEN_INVALID` when an unexpired token has no `kid` in its header or when `kid` names no loaded key. Callers can't distinguish the two cases from the response.

When an unexpired token has no `kid` in its header, the verifier returns HTTP 401 with `TOKEN_KID_MISSING`. When a token's `exp` has passed, the verifier still returns HTTP 401 with `TOKEN_EXPIRED`.

**Scope.** [Issue #12](https://github.com/example/token-gate/issues/12) remains open for the other case. When an unexpired token's `kid` names no loaded key, the verifier still returns HTTP 401 with `TOKEN_INVALID`. The remaining work is to return `TOKEN_KID_UNKNOWN` in that case.

Defers: ADR-0007 R5 to #12
````

## Change 2

### Commit message

````text
ci: cache Go modules between runs

CI downloads the same Go modules again on successive runs, even when
the dependencies haven't changed. Cache the modules so later runs can
reuse those downloads.
````

### Pull request description

````markdown
CI downloads Go modules again on each run, even when the dependencies haven't changed. The workflow now caches the modules so later runs can reuse those downloads.
````
