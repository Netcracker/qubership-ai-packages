### Commit message

```text
feat(token): distinguish and validate Kubernetes provider tokens

The trusted providers file cannot mark a provider as the issuer of
Kubernetes API server service account tokens. The token packages
therefore cannot distinguish Kubernetes tokens from Keycloak tokens.

Allow a provider to be marked as Kubernetes and derive its issuer from
the token written by the kubelet. The verified provider's mark makes
Kubernetes-specific subject and namespace checks possible.

User-visible changes.
A Kubernetes provider sets kubernetes: true and tokenFile, must list audiences, and may not set issuer or allowMissingAud; its issuer comes from the iss claim of the token the kubelet writes into the Pod.
verify.Token.Kubernetes() reports the Kubernetes mark of the provider whose key verified the token.
namespaces.Allowlist.Admit checks the kubernetes.io.namespace claim of every token from a marked provider.
A Verifier without Admit refuses every Kubernetes token with TOKEN_NAMESPACE_NOT_ALLOWED.
A Kubernetes token whose sub does not start with system:serviceaccount is refused with TOKEN_SUBJECT_INVALID and the text sub "<sub>" names no service account, and provider "<id>" issues only service account tokens.
Config.Validate refuses an unmarked provider whose id is kubernetes or whose address is an in-cluster API server name.

Not changed.
The touched packages are not wired into the service, so no request is handled differently.

Implements: ADR-0091 R6; ADR-0091 R8; ADR-0091 R10; ADR-0094 R4; ADR-0094 R5; ADR-0094 R6; ADR-0094 R7; ADR-0094 R8; ADR-0094 R10; ADR-0094 R11; ADR-0094 R12; ADR-0094 R13; ADR-0094 R16; ADR-0094 R17; ADR-0094 R18; ADR-0094 R22; ADR-0094 R24; ADR-0094 R25; ADR-0094 R27; ADR-0094 R29
Defers: ADR-0094 R20 to #175; ADR-0092 R7 to #203
```

### Pull request title

```text
feat(token): distinguish Kubernetes providers and validate their tokens
```

### Pull request description

The trusted providers file cannot mark a provider as the issuer of Kubernetes API server service account tokens. The token packages therefore cannot distinguish Kubernetes tokens from Keycloak tokens.

A Kubernetes provider sets `kubernetes: true` and `tokenFile`, must list `audiences`, and may not set `issuer` or `allowMissingAud`. Its issuer comes from the `iss` claim of the token the kubelet writes into the Pod.

`verify.Token.Kubernetes()` reports the Kubernetes mark of the provider whose key verified the token. `namespaces.Allowlist.Admit` checks the `kubernetes.io.namespace` claim of every token from a marked provider. A `Verifier` without `Admit` refuses every Kubernetes token with `TOKEN_NAMESPACE_NOT_ALLOWED`.

A Kubernetes token whose `sub` does not start with `system:serviceaccount` is refused with `TOKEN_SUBJECT_INVALID` and the text `sub "<sub>" names no service account, and provider "<id>" issues only service account tokens`. `Config.Validate` refuses an unmarked provider whose ID is `kubernetes` or whose address is an in-cluster API server name.

**Scope.** This change is stacked on [#202](https://github.com/Netcracker/qubership-authz-agent/pull/202), which is stacked on [#201](https://github.com/Netcracker/qubership-authz-agent/pull/201); merge this change after both. The touched packages are not wired into the service, so no request is handled differently. [#175](https://github.com/Netcracker/qubership-authz-agent/pull/175) covers ADR-0094 R20 and also changes `internal/token/namespaces/namespaces.go`. [#203](https://github.com/Netcracker/qubership-authz-agent/pull/203) covers ADR-0092 R7. ADR-0094 R1 requires M2M mode, which `keys` does not read; the service wiring change will bring that rule. Please open an issue for that change; it has no issue or pull request yet.

Implements: ADR-0091 R6; ADR-0091 R8; ADR-0091 R10; ADR-0094 R4; ADR-0094 R5; ADR-0094 R6; ADR-0094 R7; ADR-0094 R8; ADR-0094 R10; ADR-0094 R11; ADR-0094 R12; ADR-0094 R13; ADR-0094 R16; ADR-0094 R17; ADR-0094 R18; ADR-0094 R22; ADR-0094 R24; ADR-0094 R25; ADR-0094 R27; ADR-0094 R29  
Defers: ADR-0094 R20 to #175; ADR-0092 R7 to #203
