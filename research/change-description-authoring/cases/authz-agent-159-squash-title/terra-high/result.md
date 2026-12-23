### Commit message

```text
feat(token): identify Kubernetes providers and check token subjects

Implements: ADR-0091 R6; ADR-0091 R8; ADR-0091 R10; ADR-0094 R4; ADR-0094 R5; ADR-0094 R6; ADR-0094 R7; ADR-0094 R8; ADR-0094 R10; ADR-0094 R11; ADR-0094 R12; ADR-0094 R13; ADR-0094 R16; ADR-0094 R17; ADR-0094 R18; ADR-0094 R22; ADR-0094 R24; ADR-0094 R25; ADR-0094 R27; ADR-0094 R29
Defers: ADR-0094 R20 to #175; ADR-0092 R7 to #203
```

### Pull request title

```text
feat(token): identify Kubernetes providers and check token subjects
```

### Pull request description

The trusted providers file cannot mark a provider as the service account token issuer of a Kubernetes API server. The token packages therefore cannot distinguish a Kubernetes token from a Keycloak token.

A Kubernetes provider can set `kubernetes: true` and `tokenFile`. It takes its issuer from the `iss` claim of the token the kubelet writes into the Pod. It must list `audiences` and cannot set `issuer` or `allowMissingAud`.

**User-visible changes.**

- `verify.Token.Kubernetes()` reports the mark of the provider whose key verified the token.
- `namespaces.Allowlist.Admit` checks the `kubernetes.io.namespace` claim of every token from a marked provider.
- A `Verifier` without `Admit` refuses every Kubernetes token with `TOKEN_NAMESPACE_NOT_ALLOWED`.
- A Kubernetes token whose `sub` does not start with `system:serviceaccount` is refused with `TOKEN_SUBJECT_INVALID` and `sub "<sub>" names no service account, and provider "<id>" issues only service account tokens`.
- `Config.Validate` refuses an unmarked provider whose ID is `kubernetes` or whose address is an in-cluster API server name.

The packages are not wired into the service yet, so no request is handled differently.

This pull request is stacked on #202, which is stacked on #201; it merges after both. ADR-0094 R20 is deferred to #175, which also changes `internal/token/namespaces/namespaces.go`. ADR-0092 R7 is deferred to #203. ADR-0094 R1 requires the M2M mode, which `keys` does not read; the change that wires the packages into the service will bring it. That change has no pull request or issue yet. Please open an issue for ADR-0094 R1.

Please paste the following trailers into the squash commit body when merging.

Implements: ADR-0091 R6; ADR-0091 R8; ADR-0091 R10; ADR-0094 R4; ADR-0094 R5; ADR-0094 R6; ADR-0094 R7; ADR-0094 R8; ADR-0094 R10; ADR-0094 R11; ADR-0094 R12; ADR-0094 R13; ADR-0094 R16; ADR-0094 R17; ADR-0094 R18; ADR-0094 R22; ADR-0094 R24; ADR-0094 R25; ADR-0094 R27; ADR-0094 R29  
Defers: ADR-0094 R20 to #175; ADR-0092 R7 to #203
