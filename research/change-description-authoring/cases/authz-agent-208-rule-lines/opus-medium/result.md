## 1. Commit message

```text
feat(token): give keys that cannot be loaded a reason code of their own

A token that finds no key gets TOKEN_KID_UNKNOWN, whether its source
holds no such key or could not be asked. An outage of the identity
provider therefore looks like a stream of invented tokens. The packages
are not wired into the service yet, so no request is affected.

Separate the two cases by whether the last load got an answer about the
keys of the source. A JWKS that lacks the key is an answer, and so is
the 404 of a realm that holds no keys. A realm that held keys returns
404 only on a failed reload, so its keys stay.

A 200 response whose "keys" is null counts as an empty array and
removes the loaded keys. Treat it as a failed load, like any other
"keys" value that is not an array.

User-visible changes.
When no loaded key matches and the last load failed, the wait for it ran out, or a limit refused it, LookupOrReload returns keys.ErrKeysUnavailable instead of ErrKeyUnknown.
In that case, Verify returns the reason code TOKEN_KEYS_UNAVAILABLE with the text: the keys of iss "<iss>" cannot be loaded, so the token cannot be checked
A 200 response whose "keys" is null keeps the loaded keys instead of removing them.

Not changed.
A token whose key is missing from the JWKS, or that names a realm that does not exist, still gets TOKEN_KID_UNKNOWN.

Implements: ADR-0091 R23; ADR-0091 R37; ADR-0091 R38; ADR-0091 R39
```

## 2. Pull request title

```text
feat(token): report TOKEN_KEYS_UNAVAILABLE when the keys of a token's issuer cannot be loaded
```

## 3. Pull request description

```markdown
A token that finds no key gets `TOKEN_KID_UNKNOWN`, whether its source holds no such key or could not be asked. An outage of the identity provider therefore looks like a stream of invented tokens.

`LookupOrReload` now returns `keys.ErrKeysUnavailable` when no loaded key matches and the last load got no answer about the keys of the source: the load failed, the wait for it ran out, or a limit refused it. `Verify` turns that error into the reason code `TOKEN_KEYS_UNAVAILABLE`, with the text `the keys of iss "<iss>" cannot be loaded, so the token cannot be checked`.

A JWKS that lacks the key is an answer, and so is the 404 of a realm that holds no keys, so a token that names a realm that does not exist keeps `TOKEN_KID_UNKNOWN`. A realm that held keys returns 404 only on a failed reload, and its keys stay. A 200 response whose `keys` is not an array is a failed load and also keeps the keys. This includes `null`, which used to count as an empty array and removed them.

**Scope.** This pull request is stacked on #203, which sits on #159, #202, and #201, and merges after all four. The packages it touches are not wired into the service yet, so no request is handled differently. The next change wires them in and has no pull request yet, so the rules left to it are listed here instead of on a `Defers:` line: ADR-0092 R2, ADR-0095 R2, and ADR-0095 R16. It also adds the reason codes `TOKEN_KIND_NOT_ALLOWED` and `CALLER_NOT_M2M` from ADR-0095, which depend on the route.

Implements: ADR-0091 R23; ADR-0091 R37; ADR-0091 R38; ADR-0091 R39
```
