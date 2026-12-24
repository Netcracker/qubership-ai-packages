## Commit message

```text
feat(token): mark Kubernetes providers and check token subjects and namespaces

Implements: ADR-0091 R6; ADR-0091 R8; ADR-0091 R10; ADR-0094 R4; ADR-0094 R5; ADR-0094 R6; ADR-0094 R7; ADR-0094 R8; ADR-0094 R10; ADR-0094 R11; ADR-0094 R12; ADR-0094 R13; ADR-0094 R16; ADR-0094 R17; ADR-0094 R18; ADR-0094 R22; ADR-0094 R24; ADR-0094 R25; ADR-0094 R27; ADR-0094 R29
Defers: ADR-0094 R20 to #175; ADR-0092 R7 to #203
```

## Pull request title

feat(token): mark Kubernetes providers and check token subjects and namespaces

## Pull request description

The trusted providers file in `internal/token/keys` lacks a way to identify a Kubernetes API server as a service account token issuer. The token packages therefore cannot distinguish Kubernetes tokens from Keycloak tokens.

Providers marked with `kubernetes: true` require `tokenFile` and `audiences` and forbid `issuer` and `allowMissingAud`. The issuer comes from the `iss` claim of the token the kubelet writes into the Pod. `Config.Validate` rejects unmarked providers with the ID `kubernetes` or an in-cluster API server address.

`verify.Token.Kubernetes()` reports whether the provider whose key verified the token is marked as Kubernetes. `namespaces.Allowlist.Admit` checks the `kubernetes.io.namespace` claim of every token from a marked provider. A `Verifier` without `Admit` rejects every Kubernetes token with `TOKEN_NAMESPACE_NOT_ALLOWED`. Kubernetes tokens whose `sub` lacks the `system:serviceaccount` prefix are rejected with `TOKEN_SUBJECT_INVALID` and the message `sub "<sub>" names no service account, and provider "<id>" issues only service account tokens`.

**Scope.** The token packages are awaiting service integration. Merge the stack in order, [#201](https://github.com/Netcracker/qubership-authz-agent/pull/201), [#202](https://github.com/Netcracker/qubership-authz-agent/pull/202), then this PR. ADR-0094 R20 (the agent's own namespace in a topology without a composite) is deferred to [#175](https://github.com/Netcracker/qubership-authz-agent/pull/175), which also changes `internal/token/namespaces/namespaces.go`. ADR-0092 R7 (M2M) is deferred to [#203](https://github.com/Netcracker/qubership-authz-agent/pull/203). ADR-0094 R1 requires M2M mode, which `keys` does not read. The service integration work covering this rule still needs an issue or pull request. Open an issue to track it. When merging, paste the following trailers into the squash commit body.

Implements: ADR-0091 R6; ADR-0091 R8; ADR-0091 R10; ADR-0094 R4; ADR-0094 R5; ADR-0094 R6; ADR-0094 R7; ADR-0094 R8; ADR-0094 R10; ADR-0094 R11; ADR-0094 R12; ADR-0094 R13; ADR-0094 R16; ADR-0094 R17; ADR-0094 R18; ADR-0094 R22; ADR-0094 R24; ADR-0094 R25; ADR-0094 R27; ADR-0094 R29  
Defers: ADR-0094 R20 to #175; ADR-0092 R7 to #203
