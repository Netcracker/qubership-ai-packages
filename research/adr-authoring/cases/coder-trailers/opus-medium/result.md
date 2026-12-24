## Change 1

### Commit message

````text
feat(verify)!: refuse a token without kid as TOKEN_KID_MISSING

When the header of an unexpired token has no `kid`, the service refuses
the request with HTTP 401 and `TOKEN_INVALID`. That reason code is also
the one for a `kid` that names no loaded key, so a client cannot tell
the two failures apart. ADR-0007 R5 gives each its own reason code.

Give the missing `kid` its own reason code. The code for an unknown
`kid` is left to #12.

User-visible changes.
A token whose `exp` has not passed and whose header has no `kid` is refused with HTTP 401 and `TOKEN_KID_MISSING` instead of HTTP 401 and `TOKEN_INVALID`.

Not changed.
A token whose `exp` has not passed and whose `kid` names no loaded key is still refused with HTTP 401 and `TOKEN_INVALID`.
A token whose `exp` has passed is still refused with HTTP 401 and `TOKEN_EXPIRED`, with or without a `kid`.

Defers: ADR-0007 R5 to #12
````

### Pull request description

````markdown
**Breaking changes.** This affects clients that match on the reason code `TOKEN_INVALID` to detect a token without a `kid`.
- A token whose `exp` has not passed and whose header has no `kid` is refused with HTTP 401 and `TOKEN_KID_MISSING`, where it got HTTP 401 and `TOKEN_INVALID` before. Clients that handle this case by reason code need to match `TOKEN_KID_MISSING`.

`TOKEN_INVALID` covers both a token without a `kid` and a token whose `kid` names no loaded key, so a client cannot tell the two failures apart. ADR-0007 R5 gives each its own reason code, and this change brings in the one for the missing `kid`. A token whose `exp` has passed is still refused with HTTP 401 and `TOKEN_EXPIRED`, with or without a `kid`.

**Scope.** This is only part of ADR-0007 R5. A token whose `kid` names no loaded key still gets HTTP 401 and `TOKEN_INVALID`, not the `TOKEN_KID_UNKNOWN` that the rule requires. #12 tracks that part and stays open.

Defers: ADR-0007 R5 to #12
````

## Change 2

### Commit message

````text
ci: cache Go modules between runs

Without a module cache, each CI run downloads the Go modules again, even
when the dependencies have not changed. Keep the downloaded modules
between runs so that later runs can reuse them.
````

### Pull request description

````markdown
Without a module cache, each CI run downloads the Go modules again, even when the dependencies have not changed. The CI workflow now caches the modules between runs so that later runs can reuse them.
````
