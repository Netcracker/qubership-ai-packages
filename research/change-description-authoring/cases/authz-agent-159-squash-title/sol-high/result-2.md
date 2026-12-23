## Commit message

```text
feat(token): mark Kubernetes providers and check token subjects and namespaces

Implements: ADR-0091 R6; ADR-0091 R8; ADR-0091 R10; ADR-0094 R4; ADR-0094 R5; ADR-0094 R6; ADR-0094 R7; ADR-0094 R8; ADR-0094 R10; ADR-0094 R11; ADR-0094 R12; ADR-0094 R13; ADR-0094 R16; ADR-0094 R17; ADR-0094 R18; ADR-0094 R22; ADR-0094 R24; ADR-0094 R25; ADR-0094 R27; ADR-0094 R29
Defers: ADR-0094 R20 to #175; ADR-0092 R7 to #203
```

## Pull request title

feat(token): mark Kubernetes providers and check token subjects and namespaces

## Pull request description

The trusted providers file in `internal/token/keys` cannot identify a Kubernetes API server as an issuer of service account tokens. The token packages therefore cannot distinguish Kubernetes tokens from Keycloak tokens.

A Kubernetes provider sets `kubernetes: true` and `tokenFile`. It derives its issuer from the `iss` claim of the token the kubelet writes into the Pod and forbids an explicit `issuer`. The provider requires `audiences` and forbids `allowMissingAud`. `Config.Validate` rejects unmarked providers whose ID is `kubernetes` or whose address is an in-cluster name of the API server.

`verify.Token.Kubernetes()` reports the mark of the provider whose key verified the token. `namespaces.Allowlist.Admit` checks the `kubernetes.io.namespace` claim of every token from a marked provider. A `Verifier` without `Admit` rejects every Kubernetes token with `TOKEN_NAMESPACE_NOT_ALLOWED`. The verifier rejects Kubernetes tokens whose `sub` lacks the `system:serviceaccount` prefix with `TOKEN_SUBJECT_INVALID` and the message `sub "<sub>" names no service account, and provider "<id>" issues only service account tokens`.

**Scope.** The new behavior is confined to the token packages pending their integration into the service. This PR is stacked on [#202](https://github.com/Netcracker/qubership-authz-agent/pull/202), which depends on [#201](https://github.com/Netcracker/qubership-authz-agent/pull/201). Both must merge first.

- ADR-0094 R20 (the agent's own namespace in a topology without a composite) is covered by [#175](https://github.com/Netcracker/qubership-authz-agent/pull/175), which also changes `internal/token/namespaces/namespaces.go`.
- ADR-0092 R7 (the M2M rule) is covered by [#203](https://github.com/Netcracker/qubership-authz-agent/pull/203).
- ADR-0094 R1 requires the M2M mode, which `keys` does not read. It belongs to the service integration change, which has no issue or PR yet. Open an issue to track this rule before merging.

Paste the following trailers into the squash commit body when merging.

Implements: ADR-0091 R6; ADR-0091 R8; ADR-0091 R10; ADR-0094 R4; ADR-0094 R5; ADR-0094 R6; ADR-0094 R7; ADR-0094 R8; ADR-0094 R10; ADR-0094 R11; ADR-0094 R12; ADR-0094 R13; ADR-0094 R16; ADR-0094 R17; ADR-0094 R18; ADR-0094 R22; ADR-0094 R24; ADR-0094 R25; ADR-0094 R27; ADR-0094 R29  
Defers: ADR-0094 R20 to #175; ADR-0092 R7 to #203
