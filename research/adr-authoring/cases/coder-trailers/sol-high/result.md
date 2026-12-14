## Change 1

### Commit message

````text
fix(verify)!: report missing kid for unexpired tokens

The verifier returned HTTP 401 with `TOKEN_INVALID` for unexpired tokens
whose headers lacked `kid`. It used the same reason code when `kid`
named no loaded key.

Handle the missing field separately so clients can identify the omission.

User-visible changes.
For an unexpired token whose header lacks `kid`, the verifier returns HTTP 401 with `TOKEN_KID_MISSING`. Update clients that match `TOKEN_INVALID` for this case to handle the new reason code.

Defers: ADR-0007 R5 to #12
````

### Pull request description

````markdown
**Breaking changes.**
For an unexpired token whose header lacks `kid`, the verifier returns HTTP 401 with `TOKEN_KID_MISSING`. Update clients that match `TOKEN_INVALID` for this case to handle the new reason code.

The verifier previously used the same reason code for a missing `kid` and a `kid` that named no loaded key. A distinct code lets clients identify the missing field.

**Scope.** For an unexpired token whose `kid` names no loaded key, the verifier returns HTTP 401 with `TOKEN_INVALID`. The switch to `TOKEN_KID_UNKNOWN` is tracked in [issue #12](https://github.com/example/token-gate/issues/12).

Defers: ADR-0007 R5 to #12
````

## Change 2

### Commit message

````text
ci: cache Go modules across workflow runs

Each CI run downloaded its Go modules independently. Cache the
downloaded modules so later runs can reuse them.
````

### Pull request description

````markdown
CI runs previously downloaded their Go modules independently. The workflow now reuses modules downloaded by earlier runs when the cache is available.
````
