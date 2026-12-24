## Commit message

```text
feat(token): report TOKEN_KEYS_UNAVAILABLE when keys cannot be loaded

When no key matches a token, Verify reports TOKEN_KID_UNKNOWN even if
the issuer's keys cannot be loaded. This makes an identity provider
outage indistinguishable from tokens that name unknown keys. A JWKS
with keys set to null also clears the loaded keys.

Use the result of the last load to distinguish an unavailable key
source from an absent key. Retain loaded keys when a reload fails.
The new behavior is limited to package callers until service wiring.

User-visible changes.
If no loaded key matches, LookupOrReload returns keys.ErrKeysUnavailable when the last load failed, the wait for it timed out, or a limit prevented it.
Verify maps keys.ErrKeysUnavailable to TOKEN_KEYS_UNAVAILABLE with the message `the keys of iss "<iss>" cannot be loaded, so the token cannot be checked`.
A 200 response whose keys value is not an array, including null, counts as a failed load and preserves the loaded keys.

Not changed.
A JWKS lacking the requested key or a 404 for a realm without keys establishes key absence.
A 404 on reload for a realm that previously held keys counts as a failed reload and preserves those keys.
A token naming a nonexistent realm still gets TOKEN_KID_UNKNOWN.

Implements: ADR-0091 R23; ADR-0091 R37; ADR-0091 R38; ADR-0091 R39
```

## Pull request title

feat(token): distinguish TOKEN_KEYS_UNAVAILABLE from TOKEN_KID_UNKNOWN

## Pull request description

When no key matches a token, `Verify` reports `TOKEN_KID_UNKNOWN` even if the issuer's keys cannot be loaded. This makes an identity provider outage indistinguishable from tokens that name unknown keys. A JWKS with `keys` set to `null` also clears the loaded keys.

If no loaded key matches, `LookupOrReload` returns `keys.ErrKeysUnavailable` when the last load failed, the wait for it timed out, or a limit prevented it. `Verify` maps `keys.ErrKeysUnavailable` to `TOKEN_KEYS_UNAVAILABLE` with the message `the keys of iss "<iss>" cannot be loaded, so the token cannot be checked`.

A JWKS lacking the requested key or a 404 for a realm without keys establishes key absence. A token naming a nonexistent realm still gets `TOKEN_KID_UNKNOWN`. A 404 on reload for a realm that previously held keys counts as a failed reload and preserves those keys. A 200 response whose `keys` value is not an array, including `null`, counts as a failed load and preserves the loaded keys.

**Scope.** This PR is stacked on [#203](https://github.com/Netcracker/qubership-authz-agent/pull/203) and merges after it and its prerequisites [#159](https://github.com/Netcracker/qubership-authz-agent/pull/159), [#202](https://github.com/Netcracker/qubership-authz-agent/pull/202), and [#201](https://github.com/Netcracker/qubership-authz-agent/pull/201).

The new behavior is limited to package callers until service wiring. ADR-0092 R2, ADR-0095 R2, and ADR-0095 R16 are deferred to the wiring change, which also adds the route-dependent reason codes `TOKEN_KIND_NOT_ALLOWED` and `CALLER_NOT_M2M`. That change has no pull request yet and needs a tracking issue.

Implements: ADR-0091 R23; ADR-0091 R37; ADR-0091 R38; ADR-0091 R39
