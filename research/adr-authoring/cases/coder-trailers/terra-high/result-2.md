## Change 1

### Commit message

````text
fix(verify): report missing token key IDs

A token without a kid was refused with HTTP 401 and TOKEN_INVALID,
so clients could not distinguish a missing key ID from an invalid
token.

User-visible changes.
A token whose exp has not passed and whose header has no kid is refused with HTTP 401 and TOKEN_KID_MISSING.

Not changed.
A token whose kid names no loaded key is still refused with HTTP 401 and TOKEN_INVALID.
An expired token is still refused with HTTP 401 and TOKEN_EXPIRED.

Defers: ADR-0007 R5 to #12
````

### Pull request description

````text
**Breaking changes.** Clients that handle `TOKEN_INVALID` for a token
with no `kid` must also handle `TOKEN_KID_MISSING`. The earlier behavior
returned HTTP 401 and `TOKEN_INVALID`; the response now returns HTTP 401
and `TOKEN_KID_MISSING` when the token's `exp` has not passed.

A missing `kid` was reported as a generic invalid token, so clients
could not distinguish it from other invalid tokens. This change adds
the missing-key response required by ADR-0007 R5.

**Scope.** An unknown `kid` still returns HTTP 401 and `TOKEN_INVALID`.
Issue [#12](https://github.com/example/token-gate/issues/12) tracks the
remaining R5 behavior, so it stays open. Expired tokens continue to
return HTTP 401 and `TOKEN_EXPIRED`.

Defers: ADR-0007 R5 to #12
````

## Change 2

### Commit message

````text
ci: cache Go modules between runs

CI runs could not reuse Go modules from earlier runs. Cache the modules
between runs to reduce repeated downloads.
````

### Pull request description

````text
CI runs could not reuse Go modules from earlier runs. The workflow now
caches them between runs to reduce repeated downloads.
````
