## Change 1

### Commit message

````text
fix(verify): report missing token key IDs

A token without a kid received HTTP 401 with TOKEN_INVALID. ADR-0007
R5 calls for a distinct reason code for this case.

User-visible changes.
A token with no kid in its header receives HTTP 401 with TOKEN_KID_MISSING. Clients that handle TOKEN_INVALID for this case must also handle TOKEN_KID_MISSING.

Not changed.
A token whose kid names no loaded key still receives HTTP 401 with TOKEN_INVALID.
An expired token still receives HTTP 401 with TOKEN_EXPIRED.

Defers: ADR-0007 R5 to #12
````

### Pull request description

````markdown
**Breaking changes.**
A token with no `kid` in its header receives HTTP 401 with `TOKEN_KID_MISSING`. Clients that handle `TOKEN_INVALID` for this case must also handle `TOKEN_KID_MISSING`.

A token without a `kid` previously received HTTP 401 with `TOKEN_INVALID`. ADR-0007 R5 calls for a distinct reason code for this case.

**Scope.** A token whose `kid` names no loaded key still receives HTTP 401 with `TOKEN_INVALID`. An expired token still receives HTTP 401 with `TOKEN_EXPIRED`. Issue [#12](https://github.com/example/token-gate/issues/12) remains open for the rest of R5, including the `TOKEN_KID_UNKNOWN` response.

Defers: ADR-0007 R5 to #12
````

## Change 2

### Commit message

````text
ci: cache Go modules between runs

CI runs did not reuse Go modules between runs. Cache the modules so
subsequent runs can reuse them.
````

### Pull request description

````markdown
CI runs did not reuse Go modules between runs. This change caches the modules so subsequent runs can reuse them.
````
