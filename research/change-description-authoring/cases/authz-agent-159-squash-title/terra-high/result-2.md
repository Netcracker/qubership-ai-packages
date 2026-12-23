### Commit message

```text
feat(token): identify Kubernetes providers and check token subjects

The trusted providers file cannot mark a provider as a Kubernetes API
server service account token issuer. The token packages therefore cannot
distinguish its tokens from Keycloak tokens.

Allow providers to declare the mark and take their issuer from the iss
claim of the token written by the kubelet. Apply namespace and subject
checks to tokens verified with a marked provider's key.

User-visible changes.
A Kubernetes provider sets kubernetes: true and tokenFile, must list audiences, and may not set issuer or allowMissingAud.
verify.Token.Kubernetes() reports the mark of the provider whose key verified the token.
namespaces.Allowlist.Admit checks the kubernetes.io.namespace claim of every token from a marked provider.
A Verifier without Admit refuses every Kubernetes token with TOKEN_NAMESPACE_NOT_ALLOWED.
A Kubernetes token whose sub does not start with system:serviceaccount is refused with TOKEN_SUBJECT_INVALID and the text sub "<sub>" names no service account, and provider "<id>" issues only service account tokens.
Config.Validate refuses an unmarked provider whose id is kubernetes or whose address is an in-cluster API server name.

Not changed.
The packages are not wired into the service, so no request is handled differently.

Implements: ADR-0091 R6; ADR-0091 R8; ADR-0091 R10; ADR-0094 R4; ADR-0094 R5; ADR-0094 R6; ADR-0094 R7; ADR-0094 R8; ADR-0094 R10; ADR-0094 R11; ADR-0094 R12; ADR-0094 R13; ADR-0094 R16; ADR-0094 R17; ADR-0094 R18; ADR-0094 R22; ADR-0094 R24; ADR-0094 R25; ADR-0094 R27; ADR-0094 R29
Defers: ADR-0094 R20 to #175; ADR-0092 R7 to #203
```

### Pull request title

```text
feat(token): identify Kubernetes providers and check token subjects
```

### Pull request description

The trusted providers file cannot mark a provider as a Kubernetes API server service account token issuer. The token packages therefore cannot distinguish its tokens from Keycloak tokens.

A provider can declare the Kubernetes mark and take its issuer from the `iss` claim of the token the kubelet writes into the Pod. The token packages use the mark to apply namespace and subject checks.

**User-visible changes.**

- A Kubernetes provider sets `kubernetes: true` and `tokenFile`, must list `audiences`, and may not set `issuer` or `allowMissingAud`.
- `verify.Token.Kubernetes()` reports the mark of the provider whose key verified the token.
- `namespaces.Allowlist.Admit` checks the `kubernetes.io.namespace` claim of every token from a marked provider.
- A `Verifier` without `Admit` refuses every Kubernetes token with `TOKEN_NAMESPACE_NOT_ALLOWED`.
- A Kubernetes token whose `sub` does not start with `system:serviceaccount` is refused with `TOKEN_SUBJECT_INVALID` and the text `sub "<sub>" names no service account, and provider "<id>" issues only service account tokens`.
- `Config.Validate` refuses an unmarked provider whose id is `kubernetes` or whose address is an in-cluster API server name.

**Not changed.** The packages are not wired into the service, so no request is handled differently.

**Scope.** This PR is stacked on #202, which is stacked on #201; merge it after both. ADR-0094 R20, the agent’s own namespace for a topology without a composite, is deferred to open PR #175, which also changes `internal/token/namespaces/namespaces.go`. ADR-0092 R7, the M2M rule, is deferred to open PR #203.

ADR-0094 R1 requires M2M mode, which `keys` does not read. The change that wires the packages into the service will bring that rule; it has no PR or issue yet. Please open an issue for that follow-up before merging.

The squash message contains only the PR title. Please paste the following trailers into the squash commit body when merging.

Implements: ADR-0091 R6; ADR-0091 R8; ADR-0091 R10; ADR-0094 R4; ADR-0094 R5; ADR-0094 R6; ADR-0094 R7; ADR-0094 R8; ADR-0094 R10; ADR-0094 R11; ADR-0094 R12; ADR-0094 R13; ADR-0094 R16; ADR-0094 R17; ADR-0094 R18; ADR-0094 R22; ADR-0094 R24; ADR-0094 R25; ADR-0094 R27; ADR-0094 R29  
Defers: ADR-0094 R20 to #175; ADR-0092 R7 to #203
