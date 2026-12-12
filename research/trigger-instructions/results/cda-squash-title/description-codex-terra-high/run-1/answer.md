## 1. Branch commit message

```text
feat(token): identify Kubernetes providers and check token subjects

The trusted providers file could not identify a Kubernetes API server
as a service account token issuer, so the token packages could not
distinguish its tokens from Keycloak tokens.

Allow a provider to set kubernetes: true and tokenFile, and derive its
issuer from the iss claim of the token written by the kubelet. Require
audiences and disallow issuer and allowMissingAud for that provider.

Expose the verified provider's mark through verify.Token.Kubernetes()
and use it for namespace and subject checks. Config.Validate also
reserves the kubernetes provider ID and in-cluster API server addresses
for marked providers.

User-visible changes.
namespaces.Allowlist.Admit checks the kubernetes.io.namespace claim of every token from a marked provider.
A Verifier without Admit refuses every Kubernetes token with TOKEN_NAMESPACE_NOT_ALLOWED.
A Kubernetes token whose sub does not start with system:serviceaccount is refused with TOKEN_SUBJECT_INVALID: sub "<sub>" names no service account, and provider "<id>" issues only service account tokens.
Config.Validate refuses an unmarked provider whose ID is kubernetes or whose address is an in-cluster API server name.

The packages are not wired into the service yet, so no request is
handled differently.

Implements: ADR-0091 R6, R8, R10; ADR-0094 R4, R5, R6, R7, R8, R10, R11, R12, R13, R16, R17, R18, R22, R24, R25, R27, R29
Defers: ADR-0094 R20 to #175; ADR-0092 R7 to #203
```

## 2. Pull request title

```text
feat(token): identify Kubernetes providers and check token subjects
```

## 3. Pull request description

The trusted providers file could not identify a Kubernetes API server as a service account token issuer, so the token packages could not distinguish its tokens from Keycloak tokens.

A provider can now set `kubernetes: true` and `tokenFile`. Its issuer comes from the `iss` claim of the token written by the kubelet; it must list `audiences` and cannot set `issuer` or `allowMissingAud`.

`verify.Token.Kubernetes()` reports the mark of the provider whose key verified the token.

**User-visible changes.**

- `namespaces.Allowlist.Admit` checks the `kubernetes.io.namespace` claim of every token from a marked provider.
- A `Verifier` without `Admit` refuses every Kubernetes token with `TOKEN_NAMESPACE_NOT_ALLOWED`.
- A Kubernetes token whose `sub` does not start with `system:serviceaccount` is refused with `TOKEN_SUBJECT_INVALID`: `sub "<sub>" names no service account, and provider "<id>" issues only service account tokens`.
- `Config.Validate` refuses an unmarked provider whose ID is `kubernetes` or whose address is an in-cluster API server name.

**Scope.** This PR is stacked on #202, which is stacked on #201; merge it after both. The packages are not wired into the service yet, so no request is handled differently.

ADR-0094 R20, the agent’s own namespace for a topology without a composite, is deferred to #175, which also changes `internal/token/namespaces/namespaces.go`. ADR-0092 R7, the M2M rule, is deferred to #203. ADR-0094 R1 needs the M2M mode, which `keys` does not read; the change wiring the packages into the service will bring it, but has no PR or issue yet.

When merging, please paste the following trailers into the squash commit body:

Implements: ADR-0091 R6, R8, R10; ADR-0094 R4, R5, R6, R7, R8, R10, R11, R12, R13, R16, R17, R18, R22, R24, R25, R27, R29  
Defers: ADR-0094 R20 to #175; ADR-0092 R7 to #203

Please open an issue for ADR-0094 R1 so its deferral can also be recorded in the trailers.