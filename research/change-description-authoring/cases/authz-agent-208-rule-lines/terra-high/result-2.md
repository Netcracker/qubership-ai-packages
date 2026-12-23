### Commit message

```text
feat(token): distinguish unavailable keys from unknown keys

A token with no matching key gets TOKEN_KID_UNKNOWN whether the key
source lacks the key or the last load could not determine its keys.
An identity provider outage can therefore appear to be a stream of
invented tokens.

Distinguish a failed, timed-out, or limit-refused load from a response
that establishes which keys the source holds. A JWKS without the key
and a 404 for a realm with no keys both establish that the key is
absent. A 404 on reload of a realm that held keys is a failed load.

User-visible changes.
When no loaded key matches and the last load failed, timed out, or was refused by a limit, LookupOrReload returns keys.ErrKeysUnavailable.
For that error, Verify returns TOKEN_KEYS_UNAVAILABLE with the text `the keys of iss "<iss>" cannot be loaded, so the token cannot be checked`.
A 200 response whose `keys` value is not an array, including null, is a failed load and retains the loaded keys; null previously removed them.

Not changed.
A token naming a nonexistent realm retains TOKEN_KID_UNKNOWN.
A failed reload, including a 404 for a realm that held keys, retains those keys.

Implements: ADR-0091 R23; ADR-0091 R37; ADR-0091 R38; ADR-0091 R39
```

### Pull request title

```text
feat(token): distinguish unavailable keys from unknown keys
```

### Pull request description

A token with no matching key gets `TOKEN_KID_UNKNOWN` whether the key source lacks the key or the last load could not determine its keys. An identity provider outage can therefore appear to be a stream of invented tokens.

When no loaded key matches and the last load failed, timed out, or was refused by a limit, `LookupOrReload` returns `keys.ErrKeysUnavailable`. For that error, `Verify` returns `TOKEN_KEYS_UNAVAILABLE` with the text `the keys of iss "<iss>" cannot be loaded, so the token cannot be checked`.

A JWKS without the key and a 404 for a realm with no keys establish that the key is absent. A token naming a nonexistent realm retains `TOKEN_KID_UNKNOWN`. A 404 on reload of a realm that held keys is a failed load and retains those keys. A 200 response whose `keys` value is not an array, including `null`, is also a failed load and retains the loaded keys; `null` previously removed them.

**Scope.** This branch depends on [#203](https://github.com/Netcracker/qubership-authz-agent/pull/203), which is stacked on [#159](https://github.com/Netcracker/qubership-authz-agent/pull/159), [#202](https://github.com/Netcracker/qubership-authz-agent/pull/202), and [#201](https://github.com/Netcracker/qubership-authz-agent/pull/201). It merges after them. The packages are not wired into the service, so this change does not alter request handling.

The next change wires the packages into the service and completes ADR-0092 R2, ADR-0095 R2, and ADR-0095 R16. It also adds the route-dependent reason codes `TOKEN_KIND_NOT_ALLOWED` and `CALLER_NOT_M2M`. That change has no pull request yet; please open an issue to track the deferred rules.

Implements: ADR-0091 R23; ADR-0091 R37; ADR-0091 R38; ADR-0091 R39
