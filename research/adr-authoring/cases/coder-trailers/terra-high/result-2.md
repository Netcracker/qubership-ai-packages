## Change 1

### Commit message

````text
fix(verify): report missing token key IDs

A token without a kid receives HTTP 401 with TOKEN_INVALID, so clients
cannot distinguish a missing key ID from other invalid tokens.

User-visible changes.
When a token's exp has not passed and its header has no kid, verification returns HTTP 401 with TOKEN_KID_MISSING instead of TOKEN_INVALID. Clients that handle TOKEN_INVALID for this case must also handle TOKEN_KID_MISSING.

Not changed.
When a token's exp has not passed and its kid names no loaded key, verification still returns HTTP 401 with TOKEN_INVALID.
When a token's exp has passed, verification still returns HTTP 401 with TOKEN_EXPIRED.

Defers: ADR-0007 R5 to #12
````

### Pull request description

````markdown
**Breaking changes.**
When a token's exp has not passed and its header has no kid, verification returns HTTP 401 with TOKEN_KID_MISSING instead of TOKEN_INVALID. Clients that handle TOKEN_INVALID for this case must also handle TOKEN_KID_MISSING.

A token without a `kid` receives HTTP 401 with `TOKEN_INVALID`, so clients cannot distinguish a missing key ID from other invalid tokens. The new reason code identifies the missing-key case specified by ADR-0007 R5.

**Scope.** A token whose `exp` has not passed and whose `kid` names no loaded key still receives HTTP 401 with `TOKEN_INVALID`. Issue [#12](https://github.com/example/token-gate/issues/12) tracks the remaining `TOKEN_KID_UNKNOWN` case, so it stays open.

Defers: ADR-0007 R5 to #12
````

## Change 2

### Commit message

````text
ci: cache Go modules between runs

CI runs do not reuse Go modules from earlier runs. Cache the modules
between runs so later runs can reuse them.
````

### Pull request description

````markdown
CI runs do not reuse Go modules from earlier runs. This change caches Go modules between runs so later runs can reuse them.
````
