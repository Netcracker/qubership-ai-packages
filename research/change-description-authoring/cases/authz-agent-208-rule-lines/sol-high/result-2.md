## Commit message

```text
feat(token): distinguish unavailable keys from unknown key IDs

Verify reports TOKEN_KID_UNKNOWN when no loaded key matches the token,
even when the source's keys cannot be loaded. An identity provider outage
therefore produces the same reason code as an unknown key ID.

A 200 response with keys set to null also counts as an empty array,
causing the removal of previously loaded keys.

Use the result of the last load to determine whether the requested key
is absent. A JWKS without a matching key and a 404 for a realm with no
keys both establish that the requested key is unknown.

User-visible changes.
When no loaded key matches, LookupOrReload returns keys.ErrKeysUnavailable if the last load failed, the wait for it expired, or a limit prevented it.
Verify maps keys.ErrKeysUnavailable to TOKEN_KEYS_UNAVAILABLE with the message `the keys of iss "<iss>" cannot be loaded, so the token cannot be checked`.
A 200 response whose keys value is not an array, including null, counts as a failed load and preserves the loaded keys.
A 404 on reload of a realm that previously held keys counts as a failed load and preserves those keys.

Not changed.
Verify returns TOKEN_KID_UNKNOWN for tokens that reference nonexistent realms.

Implements: ADR-0091 R23; ADR-0091 R37; ADR-0091 R38; ADR-0091 R39
```

## Pull request title

feat(token): report TOKEN_KEYS_UNAVAILABLE when verification keys cannot be loaded

## Pull request description

`Verify` reports `TOKEN_KID_UNKNOWN` when no loaded key matches the token, even when the source's keys cannot be loaded. An identity provider outage therefore produces the same reason code as an unknown key ID. A 200 response with `keys` set to `null` also counts as an empty array, causing the removal of previously loaded keys.

When no loaded key matches, `LookupOrReload` returns `keys.ErrKeysUnavailable` if the last load failed, the wait for it expired, or a limit prevented it. `Verify` maps `keys.ErrKeysUnavailable` to `TOKEN_KEYS_UNAVAILABLE` with the message `the keys of iss "<iss>" cannot be loaded, so the token cannot be checked`.

A JWKS without a matching key and a 404 for a realm with no keys both establish that the requested key is unknown. A 200 response whose `keys` value is not an array, including `null`, counts as a failed load and preserves the loaded keys. A 404 on reload of a realm that previously held keys counts as a failed load and preserves those keys. `Verify` returns `TOKEN_KID_UNKNOWN` for tokens that reference nonexistent realms.

**Scope.** The affected packages await integration with the authorization service. That integration covers ADR-0092 R2, ADR-0095 R2, and ADR-0095 R16, along with the route-dependent reason codes `TOKEN_KIND_NOT_ALLOWED` and `CALLER_NOT_M2M`. The integration change has no pull request yet. Open an issue for the deferred rules so they can be referenced before merging. This PR is stacked on #203, which depends on #159, #202, and #201. Merge after all four.

Implements: ADR-0091 R23; ADR-0091 R37; ADR-0091 R38; ADR-0091 R39
