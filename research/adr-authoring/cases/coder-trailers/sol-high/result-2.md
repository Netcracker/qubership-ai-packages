## Change 1

### Commit message

````text
fix(verify): report TOKEN_KID_MISSING for a missing kid

The verifier returned HTTP 401 with `TOKEN_INVALID` for unexpired
tokens whose headers lacked `kid`. ADR-0007 R5 specifies a distinct
reason code for that case.

The expiration check takes precedence. It returns HTTP 401 with
`TOKEN_EXPIRED` when `exp` is earlier than the time of the check.

User-visible changes.
The verifier returns HTTP 401 with `TOKEN_KID_MISSING` when a token's `exp` has not passed and its header has no `kid`.

For an unexpired token whose `kid` names no loaded key, the verifier
returns HTTP 401 with `TOKEN_INVALID`. Issue #12 tracks the switch to
`TOKEN_KID_UNKNOWN`.

Defers: ADR-0007 R5 to #12
````

### Pull request description

````markdown
The verifier returned HTTP 401 with `TOKEN_INVALID` when an unexpired token's header lacked `kid`. ADR-0007 R5 specifies a distinct reason code for that case.

The verifier returns HTTP 401 with `TOKEN_KID_MISSING` when a token's `exp` has not passed and its header has no `kid`.

**Scope.** For an unexpired token whose `kid` names no loaded key, the verifier returns HTTP 401 with `TOKEN_INVALID`. The switch to `TOKEN_KID_UNKNOWN` is tracked in [issue #12](https://github.com/example/token-gate/issues/12).

Defers: ADR-0007 R5 to #12
````

## Change 2

### Commit message

````text
ci: cache Go modules between workflow runs

CI downloaded Go modules on each run, even when a previous run had
downloaded the same modules. Cache them so later runs can reuse them.
````

### Pull request description

````markdown
CI downloaded Go modules again on each run. The workflow now caches them between runs so a cache hit avoids downloading those modules again.
````
