## Commit message

```text
feat(token): distinguish and validate Kubernetes service account tokens

The trusted providers file in internal/token/keys cannot identify the
Kubernetes API server as an issuer of service account tokens. The token
packages therefore cannot distinguish Kubernetes tokens from Keycloak
tokens.

Add an explicit provider mark so that the token packages can apply
Kubernetes-specific checks based on the provider whose key verified the
token.

User-visible changes.
A provider marked with `kubernetes: true` must set `tokenFile` and omit `issuer`. Its issuer comes from the `iss` claim of the token the kubelet writes into the Pod.
A marked provider must list `audiences` and omit `allowMissingAud`.
`Config.Validate` rejects an unmarked provider whose ID is `kubernetes` or whose address is an in-cluster name of the API server.
`verify.Token.Kubernetes()` reports the mark of the provider whose key verified the token.
`namespaces.Allowlist.Admit` checks the `kubernetes.io.namespace` claim of every token of a marked provider.
A `Verifier` without `Admit` rejects every Kubernetes token with `TOKEN_NAMESPACE_NOT_ALLOWED`.
The verifier rejects a Kubernetes token whose `sub` does not start with `system:serviceaccount` with `TOKEN_SUBJECT_INVALID` and the message `sub "<sub>" names no service account, and provider "<id>" issues only service account tokens`.

Not changed.
The service handles authorization checks through its existing code path because the token packages await integration.

Implements: ADR-0091 R6; ADR-0091 R8; ADR-0091 R10; ADR-0094 R4; ADR-0094 R5; ADR-0094 R6; ADR-0094 R7; ADR-0094 R8; ADR-0094 R10; ADR-0094 R11; ADR-0094 R12; ADR-0094 R13; ADR-0094 R16; ADR-0094 R17; ADR-0094 R18; ADR-0094 R22; ADR-0094 R24; ADR-0094 R25; ADR-0094 R27; ADR-0094 R29
Defers: ADR-0094 R20 to #175; ADR-0092 R7 to #203
```

## Pull request title

feat(token): mark Kubernetes providers and check token subjects and namespaces

## Pull request description

The trusted providers file in `internal/token/keys` cannot identify the Kubernetes API server as an issuer of service account tokens. The token packages therefore cannot distinguish Kubernetes tokens from Keycloak tokens.

A provider marked with `kubernetes: true` must set `tokenFile` and omit `issuer`. Its issuer comes from the `iss` claim of the token the kubelet writes into the Pod.
A marked provider must list `audiences` and omit `allowMissingAud`.
`Config.Validate` rejects an unmarked provider whose ID is `kubernetes` or whose address is an in-cluster name of the API server.

`verify.Token.Kubernetes()` reports the mark of the provider whose key verified the token.
`namespaces.Allowlist.Admit` checks the `kubernetes.io.namespace` claim of every token of a marked provider.
A `Verifier` without `Admit` rejects every Kubernetes token with `TOKEN_NAMESPACE_NOT_ALLOWED`.
The verifier rejects a Kubernetes token whose `sub` does not start with `system:serviceaccount` with `TOKEN_SUBJECT_INVALID` and the message `sub "<sub>" names no service account, and provider "<id>" issues only service account tokens`.

**Scope.** Merge in stack order, [#201](https://github.com/Netcracker/qubership-authz-agent/pull/201), [#202](https://github.com/Netcracker/qubership-authz-agent/pull/202), then this PR.

ADR-0094 R20, which covers the agent's own namespace in a topology without a composite, is deferred to [#175](https://github.com/Netcracker/qubership-authz-agent/pull/175). That PR also changes `internal/token/namespaces/namespaces.go`. ADR-0092 R7, the M2M rule, is deferred to [#203](https://github.com/Netcracker/qubership-authz-agent/pull/203).

The token packages await service integration, so authorization checks continue through the existing service code. Integration also covers ADR-0094 R1 because `keys` does not read the M2M mode. There is no PR or issue for that work yet. Please open an issue to track ADR-0094 R1.

Implements: ADR-0091 R6; ADR-0091 R8; ADR-0091 R10; ADR-0094 R4; ADR-0094 R5; ADR-0094 R6; ADR-0094 R7; ADR-0094 R8; ADR-0094 R10; ADR-0094 R11; ADR-0094 R12; ADR-0094 R13; ADR-0094 R16; ADR-0094 R17; ADR-0094 R18; ADR-0094 R22; ADR-0094 R24; ADR-0094 R25; ADR-0094 R27; ADR-0094 R29  
Defers: ADR-0094 R20 to #175; ADR-0092 R7 to #203
