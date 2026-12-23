## Commit message

```text
feat(token): add TOKEN_KEYS_UNAVAILABLE reason code

Verify returns TOKEN_KID_UNKNOWN both when the requested key is absent
from its source and when the source's keys cannot be loaded. Callers
cannot distinguish an identity provider outage from unknown key IDs.

Classify a key miss by whether the last load established the key's
absence. A JWKS without the requested key and a 404 for a realm with
no keys both establish absence.

A 404 during a reload of a realm that held keys counts as a failed
reload and preserves the loaded keys.

User-visible changes.
When no loaded key matches, LookupOrReload returns keys.ErrKeysUnavailable if the last load failed, the wait expired, or a limit refused the load.
Verify maps keys.ErrKeysUnavailable to TOKEN_KEYS_UNAVAILABLE with the message "the keys of iss "<iss>" cannot be loaded, so the token cannot be checked".
A 200 response with a non-array keys value, including null, counts as a failed load and preserves loaded keys.

Not changed.
Verify returns TOKEN_KID_UNKNOWN for tokens naming nonexistent realms.
The changed packages remain outside the service's authorization request path.

Implements: ADR-0091 R23; ADR-0091 R37; ADR-0091 R38; ADR-0091 R39
```

## Pull request title

feat(token): distinguish unavailable keys from unknown keys with TOKEN_KEYS_UNAVAILABLE

## Pull request description

`Verify` returns `TOKEN_KID_UNKNOWN` both when the requested key is absent from its source and when the source's keys cannot be loaded. Callers cannot distinguish an identity provider outage from tokens naming unknown keys.

A JWKS without the requested key and a 404 for a realm with no keys both establish the key's absence. A 404 during a reload of a realm that held keys counts as a failed reload and preserves the loaded keys. A 200 response with a non-array `keys` value, including `null`, now also counts as a failed load and preserves loaded keys. Previously, `null` counted as an empty array and removed them.

When no loaded key matches, `LookupOrReload` returns `keys.ErrKeysUnavailable` if the last load failed, the wait expired, or a limit refused the load. `Verify` maps that error to `TOKEN_KEYS_UNAVAILABLE` with the message `the keys of iss "<iss>" cannot be loaded, so the token cannot be checked`. Tokens naming nonexistent realms still receive `TOKEN_KID_UNKNOWN`.

**Scope.** The changed packages are outside the service's authorization request path. This PR is stacked on [#203](https://github.com/Netcracker/qubership-authz-agent/pull/203), which is stacked on [#159](https://github.com/Netcracker/qubership-authz-agent/pull/159), [#202](https://github.com/Netcracker/qubership-authz-agent/pull/202), and [#201](https://github.com/Netcracker/qubership-authz-agent/pull/201). Merge after all four.

The service integration change covers ADR-0092 R2, ADR-0095 R2, and ADR-0095 R16, including the route-dependent reason codes `TOKEN_KIND_NOT_ALLOWED` and `CALLER_NOT_M2M`. The follow-up has no PR yet. Open a tracking issue for these deferred rules.

Implements: ADR-0091 R23; ADR-0091 R37; ADR-0091 R38; ADR-0091 R39
