### Commit message

```text
feat(token): mark Kubernetes providers and check token subjects

The trusted providers file in internal/token/keys cannot identify a
Kubernetes API server as a service account token issuer. The token
packages therefore cannot distinguish its tokens from Keycloak tokens.

Allow a provider to be marked as Kubernetes and derive its issuer from
the token written by the kubelet into the Pod. The mark lets token
verification apply service account and namespace checks.

User-visible changes.
A provider can set kubernetes: true and tokenFile; it must list audiences and cannot set issuer or allowMissingAud.
verify.Token.Kubernetes() reports the mark of the provider whose key verified the token.
namespaces.Allowlist.Admit checks the kubernetes.io.namespace claim of every token from a marked provider.
A Verifier without Admit refuses every Kubernetes token with TOKEN_NAMESPACE_NOT_ALLOWED.
A Kubernetes token whose sub does not start with system:serviceaccount is refused with TOKEN_SUBJECT_INVALID and the text sub "<sub>" names no service account, and provider "<id>" issues only service account tokens.
Config.Validate refuses an unmarked provider whose id is kubernetes or whose address is an in-cluster API server name.

Not changed.
The touched packages are not wired into the service, so no request is handled differently.

ADR-0094 R1 is deferred to the change that wires the packages into the
service; that change has no issue or pull request yet.

Implements: ADR-0091 R6; ADR-0091 R8; ADR-0091 R10; ADR-0094 R4; ADR-0094 R5; ADR-0094 R6; ADR-0094 R7; ADR-0094 R8; ADR-0094 R10; ADR-0094 R11; ADR-0094 R12; ADR-0094 R13; ADR-0094 R16; ADR-0094 R17; ADR-0094 R18; ADR-0094 R22; ADR-0094 R24; ADR-0094 R25; ADR-0094 R27; ADR-0094 R29
Defers: ADR-0094 R20 to #175; ADR-0092 R7 to #203
```

### Pull request title

feat(token): mark Kubernetes providers and check service account token subjects

### Pull request description

The trusted providers file in `internal/token/keys` cannot identify a Kubernetes API server as a service account token issuer. The token packages therefore cannot distinguish its tokens from Keycloak tokens.

A provider can set `kubernetes: true` and `tokenFile`; it must list `audiences` and cannot set `issuer` or `allowMissingAud`. Its issuer comes from the `iss` claim of the token the kubelet writes into the Pod. `verify.Token.Kubernetes()` reports the mark of the provider whose key verified the token.

`namespaces.Allowlist.Admit` checks the `kubernetes.io.namespace` claim of every token from a marked provider. A `Verifier` without `Admit` refuses every Kubernetes token with `TOKEN_NAMESPACE_NOT_ALLOWED`. A Kubernetes token whose `sub` does not start with `system:serviceaccount` is refused with `TOKEN_SUBJECT_INVALID` and the text `sub "<sub>" names no service account, and provider "<id>" issues only service account tokens`. `Config.Validate` refuses an unmarked provider whose id is `kubernetes` or whose address is an in-cluster API server name.

**Scope.** The touched packages are not wired into the service, so no request is handled differently. This PR is stacked on [#202](https://github.com/Netcracker/qubership-authz-agent/pull/202), which is stacked on [#201](https://github.com/Netcracker/qubership-authz-agent/pull/201); merge them in that order. [#175](https://github.com/Netcracker/qubership-authz-agent/pull/175) covers ADR-0094 R20 and also changes `internal/token/namespaces/namespaces.go`. [#203](https://github.com/Netcracker/qubership-authz-agent/pull/203) covers ADR-0092 R7. ADR-0094 R1 needs the M2M mode, which `keys` does not read, and is deferred to the change that wires the packages into the service. That change has no issue or pull request yet; please open an issue for it.

Implements: ADR-0091 R6; ADR-0091 R8; ADR-0091 R10; ADR-0094 R4; ADR-0094 R5; ADR-0094 R6; ADR-0094 R7; ADR-0094 R8; ADR-0094 R10; ADR-0094 R11; ADR-0094 R12; ADR-0094 R13; ADR-0094 R16; ADR-0094 R17; ADR-0094 R18; ADR-0094 R22; ADR-0094 R24; ADR-0094 R25; ADR-0094 R27; ADR-0094 R29  
Defers: ADR-0094 R20 to #175; ADR-0092 R7 to #203
