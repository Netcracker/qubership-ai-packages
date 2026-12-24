## Change 1

### Commit message

````text
fix(verify): report missing token key IDs

A token whose expiration has not passed and whose header lacks `kid`
receives HTTP 401 with `TOKEN_INVALID`, so clients cannot distinguish
a missing key ID from other invalid tokens.

User-visible changes.
When a token's expiration has not passed and its header has no `kid`, verification returns HTTP 401 with `TOKEN_KID_MISSING`.

Not changed.
When a token's `kid` names no loaded key, verification still returns HTTP 401 with `TOKEN_INVALID`.
When a token's expiration has passed, verification still returns HTTP 401 with `TOKEN_EXPIRED`.

Defers: ADR-0007 R5 to #12
````

### Pull request description

````text
**Breaking changes.**
When a token's expiration has not passed and its header has no `kid`, verification returns HTTP 401 with `TOKEN_KID_MISSING`. Update clients that handle `TOKEN_INVALID` for this case to handle the new reason code.

A token with a missing `kid` receives `TOKEN_INVALID`, so clients cannot distinguish that case from other invalid tokens.

**Scope.** Tokens whose `kid` names no loaded key still receive HTTP 401 with `TOKEN_INVALID`. Issue [#12](https://github.com/example/token-gate/issues/12) remains open to cover the `TOKEN_KID_UNKNOWN` case required by ADR-0007 R5. Expired tokens still receive HTTP 401 with `TOKEN_EXPIRED`.

Defers: ADR-0007 R5 to #12
````

## Change 2

### Commit message

````text
ci: cache Go modules between runs

CI does not retain Go modules between runs, so each run must obtain
its dependencies again. Cache the modules for reuse by later runs.
````

### Pull request description

````text
CI does not retain Go modules between runs, so each run must obtain its dependencies again. Cache the modules for reuse by later runs.
````
