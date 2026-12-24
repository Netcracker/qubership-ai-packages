## 1. Commit message

```text
feat(token): return TOKEN_KEYS_UNAVAILABLE when keys cannot be loaded

A token that finds no key gets TOKEN_KID_UNKNOWN, whether its source
holds no such key or could not be asked. An outage of the identity
provider is therefore reported like a stream of invented tokens.

Report the two cases separately. The keys count as unavailable when no
loaded key matches and the last load got no answer about the keys of the
source: the load failed, the wait for it ran out, or a limit refused it.

A JWKS that lacks the key is an answer, and so is the 404 of a realm that
holds no keys. A realm that held keys returns 404 only on a failed
reload, so its keys stay.

A 200 response whose "keys" is null counts as an empty array and removes
the loaded keys. Treat any "keys" that is not an array as a failed load
instead, so that a malformed response does not discard them.

User-visible changes.
When no loaded key matches and the last load got no answer, LookupOrReload returns keys.ErrKeysUnavailable instead of keys.ErrKeyUnknown.
In the same case, Verify returns the reason code TOKEN_KEYS_UNAVAILABLE with the text: the keys of iss "<iss>" cannot be loaded, so the token cannot be checked
When a 200 response has a "keys" that is not an array, null included, the load fails and the loaded keys stay.

Not changed.
A token that names a realm that does not exist still gets TOKEN_KID_UNKNOWN.
The service handles every request as before, because these packages are not wired into it yet.

Implements: ADR-0091 R23; ADR-0091 R37; ADR-0091 R38; ADR-0091 R39
```

## 2. Pull request title

```text
feat(token): return TOKEN_KEYS_UNAVAILABLE when the keys of an issuer cannot be loaded
```

## 3. Pull request description

```markdown
A token that finds no key gets `TOKEN_KID_UNKNOWN`, whether its source holds no such key or could not be asked. An outage of the identity provider is therefore reported like a stream of invented tokens.

`LookupOrReload` now returns `keys.ErrKeysUnavailable` when no loaded key matches and the last load got no answer about the keys of the source: the load failed, the wait for it ran out, or a limit refused it. `Verify` turns that error into the reason code `TOKEN_KEYS_UNAVAILABLE`, with the text `the keys of iss "<iss>" cannot be loaded, so the token cannot be checked`. Seven existing tests change their expectation from `ErrKeyUnknown` to `ErrKeysUnavailable` because they exercise that limit or that wait.

A JWKS that lacks the key is an answer, and so is the 404 of a realm that holds no keys. A token that names a realm that does not exist therefore keeps `TOKEN_KID_UNKNOWN`. A realm that held keys returns 404 only on a failed reload, so its keys stay.

A 200 response whose `keys` is not an array, `null` included, is now a failed load and keeps the loaded keys. Before this change, `null` counted as an empty array and removed them.

**Scope.** This pull request is stacked on #203, which sits on #159, #202, and #201, and it merges after them. The packages it touches are not wired into the service yet, so no request is handled differently. The next change wires them in and has no pull request yet. These parts are left to it:

- ADR-0092 R2, ADR-0095 R2, and ADR-0095 R16, which need the wiring. They have no `Defers:` line because there is no number to point to yet.
- The reason codes `TOKEN_KIND_NOT_ALLOWED` and `CALLER_NOT_M2M` from ADR-0095, which depend on the route.

Implements: ADR-0091 R23; ADR-0091 R37; ADR-0091 R38; ADR-0091 R39
```
