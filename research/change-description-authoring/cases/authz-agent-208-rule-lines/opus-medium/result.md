## Commit message

```text
feat(token): give keys that cannot be loaded a reason code of their own

A token that finds no key gets TOKEN_KID_UNKNOWN, whether its source
holds no such key or could not be asked. An outage of the identity
provider therefore looks like a stream of invented tokens.

A JWKS with "keys": null makes this worse: it counts as an empty array
and removes the keys that are already loaded.

Separate the two cases by whether the last load got an answer about the
keys of the source. A JWKS that lacks the key is an answer, and so is
the 404 of a realm that holds no keys. A failed load, a wait that ran
out, and a load that a limit refused are not. For a realm that held
keys, a 404 counts as a failed reload, and its keys stay.

User-visible changes.
LookupOrReload returns keys.ErrKeysUnavailable when no loaded key matches and the last load failed, the wait for it ran out, or a limit refused it.
Verify turns keys.ErrKeysUnavailable into the reason code TOKEN_KEYS_UNAVAILABLE, with the text `the keys of iss "<iss>" cannot be loaded, so the token cannot be checked`.
A 200 response whose "keys" is not an array, null included, is a failed load and keeps the loaded keys.

Not changed.
A token that names a realm that does not exist keeps TOKEN_KID_UNKNOWN.
The service handles every request as before, because these packages are not wired into it yet.

Implements: ADR-0091 R23; ADR-0091 R37; ADR-0091 R38; ADR-0091 R39
```

## Pull request title

```text
feat(token): report keys that cannot be loaded as TOKEN_KEYS_UNAVAILABLE, not TOKEN_KID_UNKNOWN
```

## Pull request description

```markdown
A token that finds no key gets `TOKEN_KID_UNKNOWN`, whether its source holds no such key or could not be asked. An outage of the identity provider therefore looks like a stream of invented tokens.

`LookupOrReload` now returns `keys.ErrKeysUnavailable` when no loaded key matches and the last load got no answer about the keys of the source: the load failed, the wait for it ran out, or a limit refused it. `Verify` turns that error into the reason code `TOKEN_KEYS_UNAVAILABLE`, with the text `the keys of iss "<iss>" cannot be loaded, so the token cannot be checked`.

A JWKS that lacks the key is an answer, and so is the 404 of a realm that holds no keys, so a token that names a realm that does not exist keeps `TOKEN_KID_UNKNOWN`. For a realm that held keys, a 404 counts as a failed reload, and its keys stay. A 200 response whose `keys` is not an array is also a failed load and keeps the loaded keys. This includes `null`, which used to count as an empty array and removed them.

**Scope.** This pull request is stacked on #203, which sits on #159, #202, and #201, and merges after them. The packages it touches are not wired into the service yet, so no request is handled differently. The next change does the wiring, which ADR-0092 R2, ADR-0095 R2, and ADR-0095 R16 need. It also adds the reason codes `TOKEN_KIND_NOT_ALLOWED` and `CALLER_NOT_M2M` from ADR-0095, because they depend on the route. That change has no pull request yet, so there is no `Defers:` line for these three rules.

Implements: ADR-0091 R23; ADR-0091 R37; ADR-0091 R38; ADR-0091 R39
```
