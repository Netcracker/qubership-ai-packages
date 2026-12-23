**Commit message**

```text
feat(token): give keys that cannot be loaded a reason code of their own

Verify gives a token that finds no key TOKEN_KID_UNKNOWN, whether its
source holds no such key or could not be asked. An outage of the
identity provider therefore reads like a stream of invented tokens.
A 200 response whose "keys" is null also counts as an empty array and
removes the loaded keys.

LookupOrReload now returns keys.ErrKeysUnavailable when no loaded key
matches and the last load got no answer about the keys of the source:
the load failed, the wait for it ran out, or a limit refused it. A JWKS
that lacks the key is an answer, and so is the 404 of a realm that holds
no keys. A 404 from a realm that held keys is a failed reload, and the
realm keeps its keys.

User-visible changes.
Verify returns reason code TOKEN_KEYS_UNAVAILABLE, with the text `the keys of iss "<iss>" cannot be loaded, so the token cannot be checked`, when LookupOrReload returns keys.ErrKeysUnavailable.
A 200 response whose "keys" is not an array, null included, is a failed load and keeps the loaded keys.

Not changed.
A token that names a realm that does not exist keeps TOKEN_KID_UNKNOWN.
The packages are not wired into the service yet, so no request is handled differently.

Implements: ADR-0091 R23; ADR-0091 R37; ADR-0091 R38; ADR-0091 R39
```

**Pull request title**

```text
feat(token): report TOKEN_KEYS_UNAVAILABLE when the keys of an issuer cannot be loaded
```

**Pull request description**

````markdown
`Verify` gives a token that finds no key `TOKEN_KID_UNKNOWN`, whether its source holds no such key or could not be asked. An outage of the identity provider therefore reads like a stream of invented tokens.

`LookupOrReload` now returns `keys.ErrKeysUnavailable` when no loaded key matches and the last load got no answer about the keys of the source: the load failed, the wait for it ran out, or a limit refused it. `Verify` turns that into the reason code `TOKEN_KEYS_UNAVAILABLE`, with this text:

```text
the keys of iss "<iss>" cannot be loaded, so the token cannot be checked
```

A JWKS that lacks the key is an answer, and so is the 404 of a realm that holds no keys. A token that names a realm that does not exist also keeps `TOKEN_KID_UNKNOWN`. A 404 from a realm that held keys is a failed reload, and the realm keeps its keys. A 200 response whose `keys` is not an array is now a failed load too and keeps the keys; this includes `null`, which used to count as an empty array and removed them.

Seven existing tests now expect `ErrKeysUnavailable` instead of `ErrKeyUnknown`, because the limit or the wait that they exercise is one of the cases above.

**Scope.** The packages are not wired into the service yet, so no request is handled differently. The wiring is left to the next change, which has no pull request yet. That change is needed for ADR-0092 R2, ADR-0095 R2, and ADR-0095 R16. It also adds the ADR-0095 reason codes `TOKEN_KIND_NOT_ALLOWED` and `CALLER_NOT_M2M`, which depend on the route. This pull request is stacked on #203, which sits on #159, #202, and #201, and merges after them.

Implements: ADR-0091 R23; ADR-0091 R37; ADR-0091 R38; ADR-0091 R39
````
