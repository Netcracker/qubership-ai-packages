## 1. Commit message

```text
feat(token): mark Kubernetes providers and check service account tokens

The trusted providers file in internal/token/keys lacks a way to mark
a provider as the service account token issuer of a Kubernetes API
server. The token packages therefore cannot distinguish Kubernetes
tokens from Keycloak tokens.

Use an explicit provider mark to apply the subject and namespace
checks specific to Kubernetes tokens.

User-visible changes.
A provider with `kubernetes: true` must set `tokenFile`, list `audiences`, and omit `issuer` and `allowMissingAud`.
The issuer of a marked provider comes from the `iss` claim of the token that the kubelet writes into the Pod.
`verify.Token.Kubernetes()` reports the mark of the provider whose key verified the token.
`namespaces.Allowlist.Admit` checks the `kubernetes.io.namespace` claim of every token of a marked provider.
A `Verifier` without `Admit` refuses every Kubernetes token with `TOKEN_NAMESPACE_NOT_ALLOWED`.
A Kubernetes token whose `sub` does not start with `system:serviceaccount` is refused with `TOKEN_SUBJECT_INVALID` and `sub "<sub>" names no service account, and provider "<id>" issues only service account tokens`.
`Config.Validate` refuses an unmarked provider whose ID is `kubernetes` or whose address is an in-cluster name of the API server.

The changes apply within the token packages, pending integration into
the service. ADR-0094 R1 requires the M2M mode, which keys does not read.

Implements: ADR-0091 R6; ADR-0091 R8; ADR-0091 R10; ADR-0094 R4; ADR-0094 R5; ADR-0094 R6; ADR-0094 R7; ADR-0094 R8; ADR-0094 R10; ADR-0094 R11; ADR-0094 R12; ADR-0094 R13; ADR-0094 R16; ADR-0094 R17; ADR-0094 R18; ADR-0094 R22; ADR-0094 R24; ADR-0094 R25; ADR-0094 R27; ADR-0094 R29
Defers: ADR-0094 R20 to #175; ADR-0092 R7 to #203
```

## 2. Pull request title

feat(token): mark Kubernetes API servers as providers and check token subjects and namespaces

## 3. Pull request description

The trusted providers file in `internal/token/keys` lacks a way to mark a provider as the service account token issuer of a Kubernetes API server. The token packages therefore cannot distinguish Kubernetes tokens from Keycloak tokens.

Use an explicit provider mark to apply the subject and namespace checks specific to Kubernetes tokens.

A provider with `kubernetes: true` must set `tokenFile`, list `audiences`, and omit `issuer` and `allowMissingAud`.
The issuer of a marked provider comes from the `iss` claim of the token that the kubelet writes into the Pod.
`verify.Token.Kubernetes()` reports the mark of the provider whose key verified the token.
`namespaces.Allowlist.Admit` checks the `kubernetes.io.namespace` claim of every token of a marked provider.
A `Verifier` without `Admit` refuses every Kubernetes token with `TOKEN_NAMESPACE_NOT_ALLOWED`.
A Kubernetes token whose `sub` does not start with `system:serviceaccount` is refused with `TOKEN_SUBJECT_INVALID` and `sub "<sub>" names no service account, and provider "<id>" issues only service account tokens`.
`Config.Validate` refuses an unmarked provider whose ID is `kubernetes` or whose address is an in-cluster name of the API server.

**Scope.** The changes apply within the token packages, pending integration into the service. This PR is stacked on [#202](https://github.com/Netcracker/qubership-authz-agent/pull/202), which is stacked on [#201](https://github.com/Netcracker/qubership-authz-agent/pull/201), and merges after both.

- [#175](https://github.com/Netcracker/qubership-authz-agent/pull/175) implements ADR-0094 R20, concerning the agent's own namespace in a topology without a composite, and also changes `internal/token/namespaces/namespaces.go`.
- [#203](https://github.com/Netcracker/qubership-authz-agent/pull/203) implements ADR-0092 R7, the M2M rule.
- ADR-0094 R1 belongs to the service integration change because it requires the M2M mode, which `keys` does not read. Open an issue to track this rule before merging. The integration change has neither an issue nor a pull request yet.

Implements: ADR-0091 R6; ADR-0091 R8; ADR-0091 R10; ADR-0094 R4; ADR-0094 R5; ADR-0094 R6; ADR-0094 R7; ADR-0094 R8; ADR-0094 R10; ADR-0094 R11; ADR-0094 R12; ADR-0094 R13; ADR-0094 R16; ADR-0094 R17; ADR-0094 R18; ADR-0094 R22; ADR-0094 R24; ADR-0094 R25; ADR-0094 R27; ADR-0094 R29  
Defers: ADR-0094 R20 to #175; ADR-0092 R7 to #203
