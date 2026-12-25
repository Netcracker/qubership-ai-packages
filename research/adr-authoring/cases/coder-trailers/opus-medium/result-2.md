## Change 1

### Commit message

````text
feat(verify)!: report a missing kid as TOKEN_KID_MISSING

A token whose header has no `kid` is refused with HTTP 401 and
TOKEN_INVALID. The same reason code covers a `kid` that names no loaded
key, so a client cannot tell from the response that its token lacks the
field. ADR-0007 R5 requires a separate reason code for each case.

Give the missing `kid` its own reason code. The unknown `kid` is left to
#12.

User-visible changes.
A token whose `exp` has not passed and whose header has no `kid` is refused with HTTP 401 and `TOKEN_KID_MISSING` instead of `TOKEN_INVALID`.

Not changed.
A token whose `exp` has not passed and whose `kid` names no loaded key is still refused with HTTP 401 and `TOKEN_INVALID`.
A token whose `exp` has passed is still refused with HTTP 401 and `TOKEN_EXPIRED`, with or without a `kid`.

Defers: ADR-0007 R5 to #12
````

### Pull request description

````markdown
**Breaking changes.** Clients that match on `TOKEN_INVALID` to detect a token without a `kid` need to handle a new reason code.
- A token whose `exp` has not passed and whose header has no `kid` is refused with HTTP 401 and `TOKEN_KID_MISSING`, where it got HTTP 401 and `TOKEN_INVALID` before. Match on `TOKEN_KID_MISSING` for this case.

`TOKEN_INVALID` covers both a missing `kid` and a `kid` that names no loaded key, so a client cannot tell from the response that its token lacks the field. ADR-0007 R5 requires a separate reason code for each case.

This change separates out the missing `kid`. The `exp` check still takes precedence: a token whose `exp` has passed gets HTTP 401 and `TOKEN_EXPIRED`, with or without a `kid`.

**Scope.** The other half of ADR-0007 R5 is left to #12, which stays open: a token whose `kid` names no loaded key still gets HTTP 401 and `TOKEN_INVALID`, not `TOKEN_KID_UNKNOWN`.

Defers: ADR-0007 R5 to #12
````

## Change 2

### Commit message

````text
ci: cache Go modules between runs

The CI workflow keeps no Go modules between runs, so each run downloads
them again. Cache them so that a later run can reuse them.
````

### Pull request description

````markdown
The CI workflow keeps no Go modules between runs, so each run downloads them again. The workflow now caches them so that a later run can reuse them.
````
