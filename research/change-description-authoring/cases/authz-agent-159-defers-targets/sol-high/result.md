## Commit message

```text
feat(token): mark Kubernetes providers and check token subjects and namespaces

The trusted providers file in internal/token/keys lacks a way to mark
the Kubernetes API server as a service account token issuer. The token
packages therefore cannot distinguish Kubernetes tokens from Keycloak
tokens.

Configure Kubernetes providers with kubernetes: true and tokenFile.
Derive the issuer from the iss claim of the token the kubelet writes
into the Pod. Require audiences and reject issuer and allowMissingAud
for marked providers.

Expose the mark of the provider whose key verified the token through
verify.Token.Kubernetes(). Check the kubernetes.io.namespace claim of
every token from a marked provider in namespaces.Allowlist.Admit.
A Verifier without Admit rejects every Kubernetes token with
TOKEN_NAMESPACE_NOT_ALLOWED.

Reject Kubernetes tokens whose sub lacks the system:serviceaccount
prefix with TOKEN_SUBJECT_INVALID and the message

    sub "<sub>" names no service account, and provider "<id>" issues only service account tokens

Config.Validate rejects unmarked providers whose ID is kubernetes or
whose address is an in-cluster name of the API server.

Service integration is pending. It will implement ADR-0094 R1, which
requires the M2M mode that keys does not read.

Implements: ADR-0091 R6; ADR-0091 R8; ADR-0091 R10; ADR-0094 R4; ADR-0094 R5; ADR-0094 R6; ADR-0094 R7; ADR-0094 R8; ADR-0094 R10; ADR-0094 R11; ADR-0094 R12; ADR-0094 R13; ADR-0094 R16; ADR-0094 R17; ADR-0094 R18; ADR-0094 R22; ADR-0094 R24; ADR-0094 R25; ADR-0094 R27; ADR-0094 R29
Defers: ADR-0094 R20 to #175; ADR-0092 R7 to #203
```

## Pull request title

feat(token): mark Kubernetes API server providers and check service account token claims

## Pull request description

The trusted providers file in `internal/token/keys` lacks a way to mark the Kubernetes API server as a service account token issuer. The token packages need this distinction from Keycloak providers to apply checks specific to Kubernetes tokens.

A Kubernetes provider now specifies `kubernetes: true` and `tokenFile`. Its issuer comes from the `iss` claim of the token the kubelet writes into the Pod. Marked providers require `audiences` and forbid `issuer` and `allowMissingAud`. `Config.Validate` also rejects unmarked providers whose ID is `kubernetes` or whose address is an in-cluster name of the API server.

`verify.Token.Kubernetes()` reports the mark of the provider whose key verified the token. `namespaces.Allowlist.Admit` checks the `kubernetes.io.namespace` claim of every token from a marked provider. A `Verifier` without `Admit` rejects every Kubernetes token with `TOKEN_NAMESPACE_NOT_ALLOWED`. Kubernetes tokens whose `sub` lacks the `system:serviceaccount` prefix are rejected with `TOKEN_SUBJECT_INVALID` and the message `sub "<sub>" names no service account, and provider "<id>" issues only service account tokens`.

**Scope.** The token packages await integration into the authorization service. This PR is stacked on [#202](https://github.com/Netcracker/qubership-authz-agent/pull/202), which is stacked on [#201](https://github.com/Netcracker/qubership-authz-agent/pull/201), and merges after both.

- ADR-0094 R20, the agent's own namespace in a topology without a composite, belongs to [#175](https://github.com/Netcracker/qubership-authz-agent/pull/175), which also changes `internal/token/namespaces/namespaces.go`.
- ADR-0092 R7, the M2M rule, belongs to [#203](https://github.com/Netcracker/qubership-authz-agent/pull/203).
- ADR-0094 R1 requires the M2M mode, which `keys` does not read. This rule belongs to service integration, for which no pull request or issue exists yet. Open a tracking issue for this rule.

Implements: ADR-0091 R6; ADR-0091 R8; ADR-0091 R10; ADR-0094 R4; ADR-0094 R5; ADR-0094 R6; ADR-0094 R7; ADR-0094 R8; ADR-0094 R10; ADR-0094 R11; ADR-0094 R12; ADR-0094 R13; ADR-0094 R16; ADR-0094 R17; ADR-0094 R18; ADR-0094 R22; ADR-0094 R24; ADR-0094 R25; ADR-0094 R27; ADR-0094 R29  
Defers: ADR-0094 R20 to #175; ADR-0092 R7 to #203
