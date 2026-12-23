## Commit message

```text
feat(token): mark Kubernetes providers and check token subjects and namespaces

Implements: ADR-0091 R6; ADR-0091 R8; ADR-0091 R10; ADR-0094 R4; ADR-0094 R5; ADR-0094 R6; ADR-0094 R7; ADR-0094 R8; ADR-0094 R10; ADR-0094 R11; ADR-0094 R12; ADR-0094 R13; ADR-0094 R16; ADR-0094 R17; ADR-0094 R18; ADR-0094 R22; ADR-0094 R24; ADR-0094 R25; ADR-0094 R27; ADR-0094 R29
Defers: ADR-0094 R20 to #175; ADR-0092 R7 to #203
```

## Pull request title

feat(token): mark Kubernetes providers and check token subjects and namespaces

## Pull request description

The trusted providers file in `internal/token/keys` lacks a marker for the Kubernetes API server as a service account token issuer. The token packages therefore cannot distinguish Kubernetes tokens from Keycloak tokens.

A provider marked with `kubernetes: true` requires `tokenFile` and `audiences` and forbids `issuer` and `allowMissingAud`. The provider derives its issuer from the `iss` claim of the token the kubelet writes into the Pod. `Config.Validate` rejects unmarked providers whose ID is `kubernetes` or whose address is an in-cluster name of the API server.

`verify.Token.Kubernetes()` reports the mark of the provider whose key verified the token. `namespaces.Allowlist.Admit` checks the `kubernetes.io.namespace` claim of every token from a marked provider. A `Verifier` without `Admit` rejects every Kubernetes token with `TOKEN_NAMESPACE_NOT_ALLOWED`. The verifier rejects Kubernetes tokens whose `sub` does not start with `system:serviceaccount` with `TOKEN_SUBJECT_INVALID` and the message `sub "<sub>" names no service account, and provider "<id>" issues only service account tokens`.

**Scope.** The affected packages still await integration into the service. This PR is stacked on [#202](https://github.com/Netcracker/qubership-authz-agent/pull/202), which is stacked on [#201](https://github.com/Netcracker/qubership-authz-agent/pull/201), and merges after both.

- ADR-0094 R20 covers the agent's own namespace in a topology without a composite and is deferred to [#175](https://github.com/Netcracker/qubership-authz-agent/pull/175), which also changes `internal/token/namespaces/namespaces.go`.
- ADR-0092 R7, the M2M rule, is deferred to [#203](https://github.com/Netcracker/qubership-authz-agent/pull/203).
- ADR-0094 R1 belongs to service integration because it requires the M2M mode, which `keys` does not read. Open a tracking issue for this rule, as the integration work has no PR or issue yet.

When merging, paste the following trailers into the body of the squash commit.

Implements: ADR-0091 R6; ADR-0091 R8; ADR-0091 R10; ADR-0094 R4; ADR-0094 R5; ADR-0094 R6; ADR-0094 R7; ADR-0094 R8; ADR-0094 R10; ADR-0094 R11; ADR-0094 R12; ADR-0094 R13; ADR-0094 R16; ADR-0094 R17; ADR-0094 R18; ADR-0094 R22; ADR-0094 R24; ADR-0094 R25; ADR-0094 R27; ADR-0094 R29  
Defers: ADR-0094 R20 to #175; ADR-0092 R7 to #203
