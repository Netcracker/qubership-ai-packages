## Commit message

```text
feat(token): give keys that cannot be loaded a reason code of their own

A token that finds no key gets TOKEN_KID_UNKNOWN, whether its source
holds no such key or could not be asked. An outage of the identity
provider therefore reads like a stream of invented tokens. Separately, a
200 response with "keys": null counts as an empty array and removes the
loaded keys.

LookupOrReload now separates a source that answered about its keys from
one that did not. A JWKS that lacks the key is an answer, and so is the
404 of a realm that holds no keys. A 404 from a realm that holds keys is
a failed reload, and the keys stay.

User-visible changes.
When no loaded key matches and the last load got no answer about the keys of the source (the load failed, the wait for it ran out, or a limit refused it), LookupOrReload returns keys.ErrKeysUnavailable, and Verify reports TOKEN_KEYS_UNAVAILABLE: the keys of iss "<iss>" cannot be loaded, so the token cannot be checked
A 200 response whose "keys" is not an array, null included, is a failed load and keeps the loaded keys.

Not changed.
A token that names a realm that does not exist still gets TOKEN_KID_UNKNOWN. No request is handled differently, because these packages are not wired into the service yet.

Implements: ADR-0091 R23; ADR-0091 R37; ADR-0091 R38; ADR-0091 R39
```

## Pull request title

```text
feat(token): report TOKEN_KEYS_UNAVAILABLE when an issuer's keys cannot be loaded
```

## Pull request description

```markdown
A token that finds no key gets `TOKEN_KID_UNKNOWN`, whether its source holds no such key or could not be asked. An outage of the identity provider therefore reads like a stream of invented tokens. Separately, a 200 response with `"keys": null` counts as an empty array and removes the loaded keys.

When no loaded key matches and the last load got no answer about the keys of the source (the load failed, the wait for it ran out, or a limit refused it), `LookupOrReload` now returns `keys.ErrKeysUnavailable`. `Verify` turns that into `TOKEN_KEYS_UNAVAILABLE`, with the text `the keys of iss "<iss>" cannot be loaded, so the token cannot be checked`. A JWKS that lacks the key is an answer, and so is the 404 of a realm that holds no keys, so a token that names a nonexistent realm keeps `TOKEN_KID_UNKNOWN`. A 404 from a realm that holds keys is a failed reload, and the keys stay. A 200 response whose `keys` is not an array, `null` included, is now a failed load too.

Seven existing tests now expect `ErrKeysUnavailable` instead of `ErrKeyUnknown`, because the limit or the wait that each exercises is one of the cases above.

**Scope.** Stacked on #203, which sits on #159, #202, and #201; this pull request merges after them. The touched packages are not wired into the service yet, so no request is handled differently. The wiring is left to the next change, which has no pull request yet. That change covers ADR-0092 R2, ADR-0095 R2, and ADR-0095 R16. It also adds the route-dependent reason codes `TOKEN_KIND_NOT_ALLOWED` and `CALLER_NOT_M2M`, which ADR-0095 lists.

Implements: ADR-0091 R23; ADR-0091 R37; ADR-0091 R38; ADR-0091 R39
```
