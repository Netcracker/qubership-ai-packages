### 1. Commit message

```text
feat(token): identify Kubernetes providers and check token subjects

Implements: ADR-0091 R6, R8, R10; ADR-0094 R4, R5, R6, R7, R8, R10, R11, R12, R13, R16, R17, R18, R22, R24, R25, R27, R29
Defers: ADR-0094 R20 to #175; ADR-0092 R7 to #203
```

### 2. Pull request title

```text
feat(token): identify Kubernetes providers and check token subjects
```

### 3. Pull request description

Before this change, the trusted providers file in `internal/token/keys` could not mark a provider as a Kubernetes API server service account token issuer. The token packages could not distinguish a Kubernetes token from a Keycloak token.

A provider can now set `kubernetes: true` and `tokenFile`. It takes its issuer from the `iss` claim of the token the kubelet writes into the Pod; it may not set `issuer`. It must list `audiences` and may not set `allowMissingAud`.

**Observable changes**

- `verify.Token.Kubernetes()` reports whether the provider whose key verified the token is marked as Kubernetes.
- `namespaces.Allowlist.Admit` checks the `kubernetes.io.namespace` claim of every token from a marked provider. A `Verifier` without `Admit` refuses every Kubernetes token with `TOKEN_NAMESPACE_NOT_ALLOWED`.
- A Kubernetes token whose `sub` does not start with `system:serviceaccount` is refused with `TOKEN_SUBJECT_INVALID` and `sub "<sub>" names no service account, and provider "<id>" issues only service account tokens`.
- `Config.Validate` refuses an unmarked provider whose ID is `kubernetes` or whose address is an in-cluster API server name.

The packages are not wired into the service yet, so no request is handled differently.

**Scope.** This PR is stacked on #202, which is stacked on #201; it merges after both. ADR-0094 R20, covering the agent’s own namespace in a topology without a composite, is deferred to #175, which also changes `internal/token/namespaces/namespaces.go`. ADR-0092 R7, the M2M rule, is deferred to #203. ADR-0094 R1 requires the M2M mode, which `keys` does not read; the change that wires the packages into the service will bring it. That change has no PR or issue yet.

Please paste the following trailers into the squash commit body when merging.

Implements: ADR-0091 R6, R8, R10; ADR-0094 R4, R5, R6, R7, R8, R10, R11, R12, R13, R16, R17, R18, R22, R24, R25, R27, R29  
Defers: ADR-0094 R20 to #175; ADR-0092 R7 to #203

Please open an issue for the service wiring that will bring ADR-0094 R1, so that the deferred rule can have a traceable target.