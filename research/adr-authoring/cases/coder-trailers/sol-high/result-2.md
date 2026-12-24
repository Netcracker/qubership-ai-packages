## Change 1

### Commit message

````text
fix(verify): return TOKEN_KID_MISSING when a token header lacks kid

The verifier returns HTTP 401 with `TOKEN_INVALID` when an unexpired
token has no `kid` in its header or when its `kid` names no loaded
key. Clients can't distinguish these failures by reason code.

Handle a missing `kid` separately so clients can identify the missing
header field.

User-visible changes.
For an unexpired token with no `kid` in its header, the verifier now returns HTTP 401 with `TOKEN_KID_MISSING`. If your client handled this case as `TOKEN_INVALID` before this change, update it to handle `TOKEN_KID_MISSING`.

Not changed.
For an unexpired token whose `kid` names no loaded key, the verifier still returns HTTP 401 with `TOKEN_INVALID`.
For an expired token, the verifier still returns HTTP 401 with `TOKEN_EXPIRED`.

Defers: ADR-0007 R5 to #12
````

### Pull request description

````markdown
**Breaking changes.** Clients that match `TOKEN_INVALID` to detect a missing `kid` need to update that check.
For an unexpired token with no `kid` in its header, the verifier now returns HTTP 401 with `TOKEN_KID_MISSING`. If your client handled this case as `TOKEN_INVALID` before this change, update it to handle `TOKEN_KID_MISSING`.

The verifier returns HTTP 401 with `TOKEN_INVALID` for both a missing `kid` and a `kid` that names no loaded key. A distinct reason code lets clients identify the missing header field.

**Scope.** [Issue #12](https://github.com/example/token-gate/issues/12) remains open for the other case in ADR-0007 R5. When an unexpired token’s `kid` names no loaded key, the verifier still returns HTTP 401 with `TOKEN_INVALID`. The rule requires `TOKEN_KID_UNKNOWN`.

Defers: ADR-0007 R5 to #12
````

## Change 2

### Commit message

````text
ci: cache Go modules between runs

CI downloads the same Go modules again when successive runs need the
same dependencies. Cache the modules so later runs can reuse them.
````

### Pull request description

````markdown
CI downloads Go modules again even when a previous run used the same dependencies. The workflow now caches Go modules between runs so it can reuse those downloads.
````
