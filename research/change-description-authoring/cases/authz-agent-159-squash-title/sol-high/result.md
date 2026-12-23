## 1. Commit message

```text
feat(token): mark Kubernetes API server providers and check token subjects and namespaces

Implements: ADR-0091 R6; ADR-0091 R8; ADR-0091 R10; ADR-0094 R4; ADR-0094 R5; ADR-0094 R6; ADR-0094 R7; ADR-0094 R8; ADR-0094 R10; ADR-0094 R11; ADR-0094 R12; ADR-0094 R13; ADR-0094 R16; ADR-0094 R17; ADR-0094 R18; ADR-0094 R22; ADR-0094 R24; ADR-0094 R25; ADR-0094 R27; ADR-0094 R29
Defers: ADR-0094 R20 to #175; ADR-0092 R7 to #203
```

## 2. Pull request title

feat(token): mark Kubernetes API server providers and check token subjects and namespaces

## 3. Pull request description

The trusted providers file in `internal/token/keys` cannot identify a provider as the service account token issuer of a Kubernetes API server. The token packages therefore cannot distinguish Kubernetes tokens from Keycloak tokens.

Providers with `kubernetes: true` require `tokenFile` and `audiences`, and disallow `issuer` and `allowMissingAud`. The issuer comes from the `iss` claim of the token the kubelet writes into the Pod. `Config.Validate` rejects an unmarked provider whose ID is `kubernetes` or whose address is an in-cluster name of the API server.

`verify.Token.Kubernetes()` reports whether the provider whose key verified the token is marked as a Kubernetes provider. `namespaces.Allowlist.Admit` checks the `kubernetes.io.namespace` claim of every token from a marked provider. A `Verifier` without `Admit` rejects all Kubernetes tokens with `TOKEN_NAMESPACE_NOT_ALLOWED`. For a Kubernetes token whose `sub` lacks the prefix `system:serviceaccount`, the verifier returns `TOKEN_SUBJECT_INVALID` with the message `sub "<sub>" names no service account, and provider "<id>" issues only service account tokens`.

**Scope.** The token packages await integration into the service's request handling. Merge #201, then #202, then this pull request.

- ADR-0094 R20 (the agent's own namespace in a topology without a composite) is deferred to #175, which also changes `internal/token/namespaces/namespaces.go`.
- ADR-0092 R7 (the M2M rule) is deferred to #203.
- ADR-0094 R1 belongs to the service integration because it requires the M2M mode, which `keys` does not read. The integration work has yet to receive a pull request or issue. Open an issue to track this rule.

When merging, paste the following trailers into the squash commit body.

Implements: ADR-0091 R6; ADR-0091 R8; ADR-0091 R10; ADR-0094 R4; ADR-0094 R5; ADR-0094 R6; ADR-0094 R7; ADR-0094 R8; ADR-0094 R10; ADR-0094 R11; ADR-0094 R12; ADR-0094 R13; ADR-0094 R16; ADR-0094 R17; ADR-0094 R18; ADR-0094 R22; ADR-0094 R24; ADR-0094 R25; ADR-0094 R27; ADR-0094 R29  
Defers: ADR-0094 R20 to #175; ADR-0092 R7 to #203
