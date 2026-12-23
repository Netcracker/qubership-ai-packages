### Commit message

```text
feat(token): distinguish unavailable keys from unknown keys

A token with no matching key gets TOKEN_KID_UNKNOWN whether the key
source lacks the key or cannot be queried. An identity provider outage
therefore looks like a stream of invented tokens.

Treat a load that fails, times out, or is refused by a limit as having
provided no answer about the source's keys. A JWKS without the key and
a 404 for a realm with no keys do provide an answer. A 404 on reload
for a realm that held keys is a failed load, so its keys are retained.

User-visible changes.
When no loaded key matches and the last load provided no answer, LookupOrReload returns keys.ErrKeysUnavailable.
When LookupOrReload returns keys.ErrKeysUnavailable, Verify returns TOKEN_KEYS_UNAVAILABLE with the text `the keys of iss "<iss>" cannot be loaded, so the token cannot be checked`.
When a 200 response has a non-array `keys` value, including null, the load fails and retains the loaded keys; null previously removed them.

Not changed.
A token naming a nonexistent realm retains TOKEN_KID_UNKNOWN.

Implements: ADR-0091 R23; ADR-0091 R37; ADR-0091 R38; ADR-0091 R39
```

### Pull request title

feat(token): distinguish unavailable keys from unknown keys

### Pull request description

A token with no matching key gets `TOKEN_KID_UNKNOWN` whether the key source lacks the key or cannot be queried. An identity provider outage therefore looks like a stream of invented tokens.

When no loaded key matches and the last load failed, timed out, or was refused by a limit, `LookupOrReload` returns `keys.ErrKeysUnavailable`. `Verify` maps it to `TOKEN_KEYS_UNAVAILABLE` with the text `the keys of iss "<iss>" cannot be loaded, so the token cannot be checked`.

A JWKS without the key and a 404 for a realm with no keys provide an answer, so a token naming a nonexistent realm retains `TOKEN_KID_UNKNOWN`. A 404 on reload for a realm that held keys is a failed load and retains those keys. A 200 response with a non-array `keys` value, including `null`, also fails the load and retains the keys; `null` previously removed them.

**Scope.** This change is stacked on [#203](https://github.com/Netcracker/qubership-authz-agent/pull/203), which sits on [#159](https://github.com/Netcracker/qubership-authz-agent/pull/159), [#202](https://github.com/Netcracker/qubership-authz-agent/pull/202), and [#201](https://github.com/Netcracker/qubership-authz-agent/pull/201); it merges after them. The packages are not wired into the service, so no request is handled differently. ADR-0092 R2, ADR-0095 R2, and ADR-0095 R16 require that wiring and are deferred, as are the route-dependent reason codes `TOKEN_KIND_NOT_ALLOWED` and `CALLER_NOT_M2M`. The wiring change has no pull request yet; please open an issue for the deferred rules.

Implements: ADR-0091 R23; ADR-0091 R37; ADR-0091 R38; ADR-0091 R39
