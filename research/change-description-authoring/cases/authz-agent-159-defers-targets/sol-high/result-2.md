## 1. Commit message

```text
feat(token): mark Kubernetes providers and validate their tokens

The trusted providers file in internal/token/keys lacks a way to mark
a Kubernetes API server as a service account token issuer. The token
packages therefore cannot distinguish Kubernetes tokens from Keycloak
tokens.

Classify tokens by the provider whose key verified them so that
Kubernetes-specific subject and namespace checks can be applied.

User-visible changes.
A provider marked kubernetes: true requires tokenFile and audiences and forbids setting issuer or allowMissingAud.
The marked provider derives its issuer from the iss claim of the token the kubelet writes into the Pod.
Config.Validate refuses an unmarked provider whose id is kubernetes or whose address is an in-cluster API server name.
verify.Token.Kubernetes() reports the Kubernetes mark of the provider whose key verified the token.
namespaces.Allowlist.Admit checks the kubernetes.io.namespace claim of every token issued by a marked provider.
A Verifier without Admit refuses every Kubernetes token with TOKEN_NAMESPACE_NOT_ALLOWED.
The verifier refuses Kubernetes tokens whose sub does not start with system:serviceaccount with TOKEN_SUBJECT_INVALID and the message: sub "<sub>" names no service account, and provider "<id>" issues only service account tokens

Not changed.
Authorization requests continue through the existing service path while the token packages await integration.

ADR-0094 R1 belongs to the service integration change because keys
does not read the M2M mode.

Implements: ADR-0091 R6; ADR-0091 R8; ADR-0091 R10; ADR-0094 R4; ADR-0094 R5; ADR-0094 R6; ADR-0094 R7; ADR-0094 R8; ADR-0094 R10; ADR-0094 R11; ADR-0094 R12; ADR-0094 R13; ADR-0094 R16; ADR-0094 R17; ADR-0094 R18; ADR-0094 R22; ADR-0094 R24; ADR-0094 R25; ADR-0094 R27; ADR-0094 R29
Defers: ADR-0094 R20 to #175; ADR-0092 R7 to #203
```

## 2. Pull request title

feat(token): mark Kubernetes providers and check token subjects and namespaces

## 3. Pull request description

The trusted providers file in `internal/token/keys` lacks a way to mark a Kubernetes API server as a service account token issuer. The token packages therefore cannot distinguish Kubernetes tokens from Keycloak tokens.

A provider marked `kubernetes: true` requires `tokenFile` and `audiences` and forbids setting `issuer` or `allowMissingAud`. The marked provider derives its issuer from the `iss` claim of the token the kubelet writes into the Pod. `Config.Validate` refuses an unmarked provider whose id is `kubernetes` or whose address is an in-cluster API server name.

`verify.Token.Kubernetes()` reports the Kubernetes mark of the provider whose key verified the token. `namespaces.Allowlist.Admit` checks the `kubernetes.io.namespace` claim of every token issued by a marked provider. A `Verifier` without `Admit` refuses every Kubernetes token with `TOKEN_NAMESPACE_NOT_ALLOWED`. The verifier refuses Kubernetes tokens whose `sub` does not start with `system:serviceaccount` with `TOKEN_SUBJECT_INVALID` and the message `sub "<sub>" names no service account, and provider "<id>" issues only service account tokens`.

**Scope.** Authorization requests continue through the existing service path while the token packages await integration. This pull request is stacked on [#202](https://github.com/Netcracker/qubership-authz-agent/pull/202), which is stacked on [#201](https://github.com/Netcracker/qubership-authz-agent/pull/201). Merge #201 and #202 in that order before this pull request.

- ADR-0094 R20 covers the agent's own namespace in a topology without a composite and belongs to [#175](https://github.com/Netcracker/qubership-authz-agent/pull/175), which also changes `internal/token/namespaces/namespaces.go`.
- ADR-0092 R7 covers the M2M rule and belongs to [#203](https://github.com/Netcracker/qubership-authz-agent/pull/203).
- ADR-0094 R1 belongs to the service integration change because `keys` does not read the M2M mode. That change has no pull request or issue yet. Open an issue to track this rule.

Implements: ADR-0091 R6; ADR-0091 R8; ADR-0091 R10; ADR-0094 R4; ADR-0094 R5; ADR-0094 R6; ADR-0094 R7; ADR-0094 R8; ADR-0094 R10; ADR-0094 R11; ADR-0094 R12; ADR-0094 R13; ADR-0094 R16; ADR-0094 R17; ADR-0094 R18; ADR-0094 R22; ADR-0094 R24; ADR-0094 R25; ADR-0094 R27; ADR-0094 R29  
Defers: ADR-0094 R20 to #175; ADR-0092 R7 to #203
