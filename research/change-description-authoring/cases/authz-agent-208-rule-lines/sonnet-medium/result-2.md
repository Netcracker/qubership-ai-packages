**1. Commit message**

```text
feat(token): give keys that cannot be loaded a reason code of their own

A token that matches no loaded key gets TOKEN_KID_UNKNOWN both when its
source holds no such key and when the keys of the source cannot be
loaded. An outage of the identity provider therefore reads like a stream
of invented tokens. In addition, a 200 response with "keys": null counts
as an empty array and removes the loaded keys.

Report the two cases separately. LookupOrReload returns
keys.ErrKeysUnavailable when no loaded key matches and the last load got
no answer about the keys of the source, and Verify turns that error into
a reason code. A JWKS that lacks the key is an answer, and so is the 404
of a realm that holds no keys. For a realm that holds keys, a 404 is a
failed reload, and the keys stay.

User-visible changes.
Verify returns TOKEN_KEYS_UNAVAILABLE, "the keys of iss "<iss>" cannot be loaded, so the token cannot be checked", when no loaded key matches and the last load failed, the wait for it ran out, or a limit refused it.
A 200 response whose "keys" is not an array, null included, is a failed load, and the loaded keys stay.

Not changed.
A token that names a realm that does not exist still gets TOKEN_KID_UNKNOWN.

The packages are not wired into the service yet, so no request is handled
differently.

Implements: ADR-0091 R23; ADR-0091 R37; ADR-0091 R38; ADR-0091 R39
```

**2. Pull request title**

```text
feat(token): give keys that cannot be loaded a reason code of their own
```

**3. Pull request description**

````markdown
A token that matches no loaded key gets `TOKEN_KID_UNKNOWN` both when its source holds no such key and when the keys of the source cannot be loaded. An outage of the identity provider therefore reads like a stream of invented tokens.

When no loaded key matches and the last load got no answer about the keys of the source (the load failed, the wait for it ran out, or a limit refused it), `LookupOrReload` now returns `keys.ErrKeysUnavailable`. `Verify` turns that into `TOKEN_KEYS_UNAVAILABLE`, with the text `the keys of iss "<iss>" cannot be loaded, so the token cannot be checked`. A JWKS that lacks the key is an answer, and so is the 404 of a realm that holds no keys, so a token that names a nonexistent realm still gets `TOKEN_KID_UNKNOWN`. For a realm that holds keys, a 404 is a failed reload, and the keys stay. A 200 response whose `keys` is not an array is also a failed load that keeps the keys; before this change, `null` counted as an empty array and removed them.

Seven existing tests now expect `ErrKeysUnavailable` instead of `ErrKeyUnknown`, because the limit or the wait that they exercise is one of the cases above.

**Scope.** The packages this change touches are not wired into the service yet, so no request is handled differently. The next change, which has no pull request yet, wires them in. ADR-0092 R2, ADR-0095 R2, and ADR-0095 R16 need that wiring. It also adds the ADR-0095 reason codes `TOKEN_KIND_NOT_ALLOWED` and `CALLER_NOT_M2M`, which depend on the route. This pull request is stacked on #203, which sits on #159, #202, and #201, and merges after them.

Implements: ADR-0091 R23; ADR-0091 R37; ADR-0091 R38; ADR-0091 R39
````
