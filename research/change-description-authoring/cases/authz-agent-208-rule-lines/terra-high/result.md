### Commit message

```text
feat(token): distinguish unavailable keys from unknown keys

A token whose key is not loaded gets TOKEN_KID_UNKNOWN whether the key
is absent or its source could not be queried. An identity provider outage
therefore looks like a stream of invented tokens.

Treat a successful response without the key as an answer. Treat a failed
load, an expired wait, or a load refused by a limit as unavailable keys.
A 404 for a realm that has never held keys is an answer; a 404 on reload
of a realm that held keys is a failed load.

User-visible changes.
When no loaded key matches and the last load got no answer about the source's keys, LookupOrReload returns keys.ErrKeysUnavailable instead of ErrKeyUnknown.
For that error, Verify returns TOKEN_KEYS_UNAVAILABLE with the text `the keys of iss "<iss>" cannot be loaded, so the token cannot be checked`.
A 200 response whose keys value is not an array, including null, fails the load and preserves the existing keys; null previously removed them.

Not changed.
A token naming a realm that does not exist gets TOKEN_KID_UNKNOWN.
A failed reload of a realm that held keys preserves those keys.

The packages are not wired into the service, so no request is handled
differently. ADR-0092 R2, ADR-0095 R2, and ADR-0095 R16 require that
wiring and are deferred to a change that has no pull request yet.

Implements: ADR-0091 R23; ADR-0091 R37; ADR-0091 R38; ADR-0091 R39
```

### Pull request title

feat(token): distinguish unavailable signing keys from unknown keys

### Pull request description

A token whose key is not loaded gets `TOKEN_KID_UNKNOWN` whether the key is absent or its source could not be queried. An identity provider outage therefore looks like a stream of invented tokens.

When no loaded key matches and the last load got no answer about the source’s keys, `LookupOrReload` returns `keys.ErrKeysUnavailable` instead of `ErrKeyUnknown`. `Verify` maps it to `TOKEN_KEYS_UNAVAILABLE` with the text `the keys of iss "<iss>" cannot be loaded, so the token cannot be checked`.

A JWKS without the key is an answer, as is a 404 for a realm that has never held keys. A 404 on reload of a realm that held keys is a failed load and preserves those keys. A 200 response whose `keys` value is not an array, including `null`, also fails the load and preserves the keys; `null` previously removed them. A token naming a realm that does not exist still gets `TOKEN_KID_UNKNOWN`.

**Scope.** This change is stacked on #203, which is stacked on #159, #202, and #201; it merges after them. The packages are not wired into the service, so no request is handled differently. ADR-0092 R2, ADR-0095 R2, and ADR-0095 R16 are deferred to the wiring change, which has no pull request yet. That change also adds the route-dependent reason codes `TOKEN_KIND_NOT_ALLOWED` and `CALLER_NOT_M2M`. Please open an issue for the deferred rules so the `Defers:` line can reference it.

Implements: ADR-0091 R23; ADR-0091 R37; ADR-0091 R38; ADR-0091 R39
