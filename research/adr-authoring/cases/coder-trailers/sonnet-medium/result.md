## Change 1

### Commit message

````text
feat(verify): refuse a token with no kid as TOKEN_KID_MISSING

ADR-0007 R5 gives a token with no kid in its header its own reason code.
The verifier refuses such a token with TOKEN_INVALID, so a client cannot
tell the missing header field from other causes of that code.

Add a branch for the missing kid. The unknown-kid case of the same rule
is left to a later change.

User-visible changes.
A token whose exp has not passed and whose header has no kid now gets HTTP 401 TOKEN_KID_MISSING instead of TOKEN_INVALID, so a client that matches TOKEN_INVALID for this case must match TOKEN_KID_MISSING.

Not changed.
A token whose kid names no loaded key still gets HTTP 401 TOKEN_INVALID.
A token whose exp has passed still gets HTTP 401 TOKEN_EXPIRED.

Defers: ADR-0007 R5 to #12
````

### Pull request description

````markdown
**Breaking changes.**
A token whose `exp` has not passed and whose header has no `kid` now gets HTTP 401 `TOKEN_KID_MISSING` instead of `TOKEN_INVALID`. A client that matches `TOKEN_INVALID` for this case must match `TOKEN_KID_MISSING`.

ADR-0007 R5 gives a missing `kid` its own reason code. Without this change, a client gets `TOKEN_INVALID` and cannot tell the missing header field from other causes of that code.

**Scope.** This is the missing-`kid` half of ADR-0007 R5. A token whose `kid` names no loaded key still gets HTTP 401 `TOKEN_INVALID` rather than `TOKEN_KID_UNKNOWN`, which is left to #12. An expired token still gets `TOKEN_EXPIRED`.

Defers: ADR-0007 R5 to #12
````

## Change 2

### Commit message

````text
ci: cache Go modules between runs

CI runs do not reuse downloaded Go modules. Cache them so that a later
run can restore them instead of downloading them again.
````

### Pull request description

````markdown
CI runs do not reuse downloaded Go modules. This change caches them in `.github/workflows/ci.yml`, so that a later run can restore them instead of downloading them again.
````
