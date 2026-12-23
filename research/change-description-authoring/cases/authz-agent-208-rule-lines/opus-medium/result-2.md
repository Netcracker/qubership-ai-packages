## 1. Commit message

```text
feat(token): report keys that cannot be loaded as TOKEN_KEYS_UNAVAILABLE

A token that matches no loaded key gets TOKEN_KID_UNKNOWN both when its
source has no such key and when the source cannot be asked. An outage of
the identity provider is therefore indistinguishable from a stream of
invented tokens.

Give the second case its own error and reason code. It applies when no
loaded key matches and the last load got no answer about the keys of the
source: the load failed, the wait for it ran out, or a limit refused it.
A JWKS that lacks the key is an answer, and so is a 404 for a realm that
holds no keys. For a realm that held keys, a 404 is a failed reload, and
the keys stay.

A 200 response whose "keys" is not an array says nothing about the keys
either, so it is a failed load. That includes null, which counts as an
empty array before this change and removes the loaded keys.

User-visible changes.
When no loaded key matches and the last load failed, timed out, or was refused by a limit, LookupOrReload returns keys.ErrKeysUnavailable instead of ErrKeyUnknown.
In the same case, Verify returns the reason code TOKEN_KEYS_UNAVAILABLE with the text `the keys of iss "<iss>" cannot be loaded, so the token cannot be checked`.
When a 200 response has "keys": null, the loaded keys stay instead of being removed.

Not changed.
A token that names a realm that does not exist still gets TOKEN_KID_UNKNOWN.
The service does not use these packages yet, so no request is handled differently.

Implements: ADR-0091 R23; ADR-0091 R37; ADR-0091 R38; ADR-0091 R39
```

## 2. Pull request title

```text
feat(token): report keys that cannot be loaded as TOKEN_KEYS_UNAVAILABLE, not TOKEN_KID_UNKNOWN
```

## 3. Pull request description

```markdown
A token that matches no loaded key gets `TOKEN_KID_UNKNOWN` both when its source has no such key and when the source cannot be asked. An outage of the identity provider is therefore indistinguishable from a stream of invented tokens.

`LookupOrReload` now returns `keys.ErrKeysUnavailable` when no loaded key matches and the last load got no answer about the keys of the source: the load failed, the wait for it ran out, or a limit refused it. `Verify` turns that error into the reason code `TOKEN_KEYS_UNAVAILABLE`, with the text `the keys of iss "<iss>" cannot be loaded, so the token cannot be checked`.

What counts as an answer decides which code a token gets:

- A JWKS that lacks the key is an answer, and so is a 404 for a realm that holds no keys. A token that names a realm that does not exist therefore keeps `TOKEN_KID_UNKNOWN`.
- For a realm that held keys, a 404 is a failed reload, and the keys stay.
- A 200 response whose `keys` is not an array is a failed load, and the loaded keys stay. This includes `null`, which used to count as an empty array and removed them.

The service does not use these packages yet, so no request is handled differently.

**Scope.** This pull request is stacked on #203, which sits on #159, #202, and #201, and it merges after all four. Three rules are left out on purpose because they need the packages wired into the service: ADR-0092 R2, ADR-0095 R2, and ADR-0095 R16. The wiring change covers them and has no issue or pull request yet, so there is no `Defers:` line. The reason codes `TOKEN_KIND_NOT_ALLOWED` and `CALLER_NOT_M2M` from ADR-0095 depend on the route and are also left to the wiring change.

Implements: ADR-0091 R23; ADR-0091 R37; ADR-0091 R38; ADR-0091 R39
```
