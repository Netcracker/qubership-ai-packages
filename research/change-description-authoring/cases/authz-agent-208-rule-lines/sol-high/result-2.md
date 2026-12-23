## Commit message

```text
feat(token): distinguish unavailable keys from unknown key IDs

Verify reports TOKEN_KID_UNKNOWN whenever no matching key is found,
whether the source lacks the key or its keys cannot be loaded. An
identity provider outage therefore produces the same reason code as
tokens with unknown key IDs.

Classify a missing key using the outcome of the last load. A failed
reload also gives no basis for discarding previously loaded keys.

User-visible changes.
LookupOrReload returns keys.ErrKeysUnavailable when no loaded key matches and the load fails, the wait expires, or a limit prevents the load.
Verify maps keys.ErrKeysUnavailable to TOKEN_KEYS_UNAVAILABLE with the message `the keys of iss "<iss>" cannot be loaded, so the token cannot be checked`.
A 404 for a realm that previously held keys counts as a failed reload and preserves those keys.
A 200 response whose `keys` value is not an array counts as a failed load and preserves the loaded keys, including when `null` previously cleared them.

Not changed.
A JWKS without the requested key and a 404 for a realm that holds no keys establish that the key is absent.
Verify returns TOKEN_KID_UNKNOWN for a token naming a nonexistent realm.

The packages are awaiting integration into the service.

Implements: ADR-0091 R23; ADR-0091 R37; ADR-0091 R38; ADR-0091 R39
```

## Pull request title

feat(token): distinguish unavailable keys from unknown key IDs with TOKEN_KEYS_UNAVAILABLE

## Pull request description

When no matching key is found, `Verify` reports `TOKEN_KID_UNKNOWN` both when the source lacks the key and when its keys cannot be loaded. An identity provider outage therefore produces the same reason code as tokens with unknown key IDs.

`LookupOrReload` returns `keys.ErrKeysUnavailable` when no loaded key matches and the load fails, the wait expires, or a limit prevents the load. `Verify` maps this error to `TOKEN_KEYS_UNAVAILABLE` with the message `the keys of iss "<iss>" cannot be loaded, so the token cannot be checked`.

A JWKS without the requested key and a 404 for a realm that holds no keys establish that the key is absent. A token naming a nonexistent realm gets `TOKEN_KID_UNKNOWN`. A 404 for a realm that previously held keys counts as a failed reload and preserves those keys. A 200 response whose `keys` value is not an array also counts as a failed load and preserves the loaded keys. Previously, `null` counted as an empty array and cleared them.

**Scope.** This PR is stacked on [#203](https://github.com/Netcracker/qubership-authz-agent/pull/203), which depends on [#159](https://github.com/Netcracker/qubership-authz-agent/pull/159), [#202](https://github.com/Netcracker/qubership-authz-agent/pull/202), and [#201](https://github.com/Netcracker/qubership-authz-agent/pull/201). All four must merge first. The packages are awaiting integration into the service, so this change affects package callers only. The integration change covers ADR-0092 R2, ADR-0095 R2, and ADR-0095 R16 and adds the route-dependent reason codes `TOKEN_KIND_NOT_ALLOWED` and `CALLER_NOT_M2M`. Open a tracking issue for that change, which has no pull request yet.

Implements: ADR-0091 R23; ADR-0091 R37; ADR-0091 R38; ADR-0091 R39
