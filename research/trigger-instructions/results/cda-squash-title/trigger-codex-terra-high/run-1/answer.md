### 1. Commit message

```text
feat(token): recognize Kubernetes providers and check token subjects

Implements: ADR-0091 R6, R8, R10; ADR-0094 R4, R5, R6, R7, R8, R10, R11, R12, R13, R16, R17, R18, R22, R24, R25, R27, R29
Defers: ADR-0094 R20 to #175; ADR-0092 R7 to #203
```

### 2. Pull request title

```text
feat(token): recognize Kubernetes providers and check token subjects
```

### 3. Pull request description

Before this change, the trusted providers file could not mark a provider as a Kubernetes API server service account token issuer. The token packages therefore could not distinguish Kubernetes tokens from Keycloak tokens.

A Kubernetes provider sets `kubernetes: true` and `tokenFile`; its issuer comes from the `iss` claim of the token the kubelet writes into the Pod. It must list `audiences` and cannot set `issuer` or `allowMissingAud`.

- `verify.Token.Kubernetes()` reports the mark of the provider whose key verified the token.
- `namespaces.Allowlist.Admit` checks the `kubernetes.io.namespace` claim of every token from a marked provider.
- A `Verifier` without `Admit` refuses every Kubernetes token with `TOKEN_NAMESPACE_NOT_ALLOWED`.
- A Kubernetes token whose `sub` does not start with `system:serviceaccount` is refused with `TOKEN_SUBJECT_INVALID` and `sub "<sub>" names no service account, and provider "<id>" issues only service account tokens`.
- `Config.Validate` refuses an unmarked provider whose ID is `kubernetes` or whose address is an in-cluster API server name.

**Scope.** This PR is stacked on #202, which is stacked on #201; merge it after both. The packages are not yet wired into the service, so no request is handled differently.

ADR-0094 R20 is deferred to #175, which also changes `internal/token/namespaces/namespaces.go`. ADR-0092 R7 is deferred to #203. ADR-0094 R1 needs the M2M mode, which `keys` does not read; the change that wires the packages into the service will bring it. That change has no PR or issue yet.

Please paste the following trailers into the squash commit body when merging:

Implements: ADR-0091 R6, R8, R10; ADR-0094 R4, R5, R6, R7, R8, R10, R11, R12, R13, R16, R17, R18, R22, R24, R25, R27, R29  
Defers: ADR-0094 R20 to #175; ADR-0092 R7 to #203

Please open an issue for ADR-0094 R1 and add it to the `Defers:` line once its number exists.