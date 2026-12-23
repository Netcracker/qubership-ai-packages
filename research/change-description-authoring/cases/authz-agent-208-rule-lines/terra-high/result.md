### Commit message

```text
feat(token): distinguish unavailable keys from unknown keys

A token with no matching key gets TOKEN_KID_UNKNOWN whether the key
source lacks the key or could not be queried. An identity provider
outage therefore looks like a stream of invented tokens.

Distinguish a load that got no answer from an answer that lacks the
key. A JWKS without the key is an answer, as is a 404 for a realm
that holds no keys. A 404 on reload of a realm that held keys is a
failed load, so its keys are retained.

**User-visible changes.**
When no loaded key matches and the last load failed, timed out, or was refused by a limit, LookupOrReload returns keys.ErrKeysUnavailable instead of ErrKeyUnknown.
For that error, Verify returns TOKEN_KEYS_UNAVAILABLE with the text `the keys of iss "<iss>" cannot be loaded, so the token cannot be checked`.
A 200 response whose keys value is not an array, including null, fails the load and retains the keys; null previously removed them.

**Not changed.**
A token naming a realm that does not exist keeps TOKEN_KID_UNKNOWN.

Implements: ADR-0091 R23; ADR-0091 R37; ADR-0091 R38; ADR-0091 R39
```

### Pull request title

```text
feat(token): distinguish unavailable keys from unknown keys
```

### Pull request description

A token with no matching key gets `TOKEN_KID_UNKNOWN` whether the key source lacks the key or could not be queried. An identity provider outage therefore looks like a stream of invented tokens.

When no loaded key matches and the last load failed, timed out, or was refused by a limit, `LookupOrReload` returns `keys.ErrKeysUnavailable` instead of `ErrKeyUnknown`. For that error, `Verify` returns `TOKEN_KEYS_UNAVAILABLE` with the text `the keys of iss "<iss>" cannot be loaded, so the token cannot be checked`.

A JWKS without the key is an answer, as is a 404 for a realm that holds no keys. A 404 on reload of a realm that held keys is a failed load, so its keys are retained. A 200 response whose `keys` value is not an array, including `null`, also fails the load and retains the keys; `null` previously removed them. A token naming a realm that does not exist keeps `TOKEN_KID_UNKNOWN`.

Seven existing tests change their expected error from `ErrKeyUnknown` to `ErrKeysUnavailable` for the limit or wait conditions they exercise.

**Scope.** This PR is stacked on #203, which is stacked on #159, #202, and #201; it merges after them. The affected packages are not wired into the service, so no request is handled differently. Service wiring is left to the next change, which has no pull request or issue yet. It covers ADR-0092 R2, ADR-0095 R2, and ADR-0095 R16, and adds the route-dependent reason codes `TOKEN_KIND_NOT_ALLOWED` and `CALLER_NOT_M2M`. Please open an issue for that follow-up before merging so the deferred rules can be linked.

Implements: ADR-0091 R23; ADR-0091 R37; ADR-0091 R38; ADR-0091 R39
