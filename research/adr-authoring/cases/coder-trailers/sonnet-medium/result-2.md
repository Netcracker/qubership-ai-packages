## Change 1

### Commit message

````text
feat(verify): return TOKEN_KID_MISSING for a token with no kid

A token whose header has no kid is refused with TOKEN_INVALID, the same
reason code as a token whose kid names no loaded key. ADR-0007 R5 gives
the missing kid its own reason code, so add a branch for it in
internal/verify.

User-visible changes.
Breaking: a token with no kid in its header and an exp that has not passed now gets HTTP 401 with TOKEN_KID_MISSING instead of TOKEN_INVALID; a client that matches TOKEN_INVALID for this case must match TOKEN_KID_MISSING.

Not changed.
A token whose kid names no loaded key still gets HTTP 401 with TOKEN_INVALID.
A token whose exp has passed still gets HTTP 401 with TOKEN_EXPIRED.

Defers: ADR-0007 R5 to #12
````

### Pull request description

````markdown
**Breaking changes.**
Clients that match on the reason code of a refused token are affected:

- A token with no `kid` in its header and an `exp` that has not passed now gets HTTP 401 with `TOKEN_KID_MISSING` instead of `TOKEN_INVALID`. A client that matches `TOKEN_INVALID` for this case must match `TOKEN_KID_MISSING`.

ADR-0007 R5 gives a token with no `kid` its own reason code, but `internal/verify` refuses it with `TOKEN_INVALID`, the same code as for a `kid` that names no loaded key.

**Scope.** This change covers only the missing-`kid` case of ADR-0007 R5. A token whose `kid` names no loaded key still gets `TOKEN_INVALID`, not `TOKEN_KID_UNKNOWN`; #12 tracks the rest of the rule. A token whose `exp` has passed still gets `TOKEN_EXPIRED`.

Defers: ADR-0007 R5 to #12
````

## Change 2

### Commit message

````text
ci: cache Go modules between runs

The CI workflow does not keep Go modules from one run to the next. Cache
them so that later runs can reuse them.
````

### Pull request description

````markdown
The CI workflow does not keep Go modules from one run to the next. This change caches them so that later runs can reuse them.
````
