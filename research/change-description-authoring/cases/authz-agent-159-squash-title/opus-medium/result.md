## 1. Commit message

```text
feat(token): mark Kubernetes providers and check the namespace and sub of their tokens

The trusted providers file of internal/token/keys cannot mark a provider
as the service account token issuer of a Kubernetes API server. Nothing
in the token packages can therefore tell a Kubernetes token from a
Keycloak one.

A provider now carries that mark as "kubernetes: true", together with
tokenFile. It takes its issuer from the iss of the token that the kubelet
writes into the Pod, so the file may not set one.
verify.Token.Kubernetes() reports the mark of the provider whose key
verified the token, and the namespace and sub checks apply to the tokens
of a marked provider.

User-visible changes.
Config.Validate refuses a provider without the mark whose id is kubernetes or whose address is an in-cluster name of the API server.
A marked provider has to set tokenFile and list audiences, and may not set issuer or allowMissingAud.
namespaces.Allowlist.Admit checks the kubernetes.io.namespace claim of every token of a marked provider.
A Verifier without Admit refuses every Kubernetes token with TOKEN_NAMESPACE_NOT_ALLOWED.
A Kubernetes token whose sub does not start with system:serviceaccount is refused with TOKEN_SUBJECT_INVALID: sub "<sub>" names no service account, and provider "<id>" issues only service account tokens

Not changed.
The service handles every request as before, because the packages this commit touches are not wired into it yet.

Implements: ADR-0091 R6; ADR-0091 R8; ADR-0091 R10; ADR-0094 R4; ADR-0094 R5; ADR-0094 R6; ADR-0094 R7; ADR-0094 R8; ADR-0094 R10; ADR-0094 R11; ADR-0094 R12; ADR-0094 R13; ADR-0094 R16; ADR-0094 R17; ADR-0094 R18; ADR-0094 R22; ADR-0094 R24; ADR-0094 R25; ADR-0094 R27; ADR-0094 R29
Defers: ADR-0094 R20 to #175; ADR-0092 R7 to #203
```

## 2. Pull request title

```text
feat(token): mark Kubernetes providers and check the namespace and sub of their tokens
```

## 3. Pull request description

```markdown
The trusted providers file of `internal/token/keys` cannot mark a provider as the service account token issuer of a Kubernetes API server. Nothing in the token packages can therefore tell a Kubernetes token from a Keycloak one.

A provider now carries that mark as `kubernetes: true`, together with `tokenFile`. It may not set `issuer`: it takes its issuer from the `iss` of the token that the kubelet writes into the Pod. It has to list `audiences` and may not set `allowMissingAud`. `Config.Validate` refuses a provider without the mark whose id is `kubernetes` or whose address is an in-cluster name of the API server.

`verify.Token.Kubernetes()` reports the mark of the provider whose key verified the token. Two checks apply to the tokens of a marked provider:

- **Namespace:** `namespaces.Allowlist.Admit` checks the `kubernetes.io.namespace` claim of every such token. A `Verifier` without `Admit` refuses all of them with `TOKEN_NAMESPACE_NOT_ALLOWED`.
- **Subject:** a token whose `sub` does not start with `system:serviceaccount` is refused with `TOKEN_SUBJECT_INVALID` and the text `sub "<sub>" names no service account, and provider "<id>" issues only service account tokens`.

The packages this change touches are not wired into the service yet, so no request is handled differently.

**Scope.** This pull request is stacked on #202, which sits on #201, and merges after both. Three rules are left out:

- ADR-0094 R20, the agent's own namespace for a topology without a composite, comes with #175. That pull request is open and also changes `internal/token/namespaces/namespaces.go`.
- ADR-0092 R7, the M2M rule, comes with #203, which is also open.
- ADR-0094 R1 needs the M2M mode, which `keys` does not read. It belongs to the change that wires the packages into the service. That change has no issue or pull request yet, so the rule is not in the `Defers:` line.

The squash message keeps only the title, so whoever merges, please paste the two trailers below into the body of the squash commit.

Implements: ADR-0091 R6; ADR-0091 R8; ADR-0091 R10; ADR-0094 R4; ADR-0094 R5; ADR-0094 R6; ADR-0094 R7; ADR-0094 R8; ADR-0094 R10; ADR-0094 R11; ADR-0094 R12; ADR-0094 R13; ADR-0094 R16; ADR-0094 R17; ADR-0094 R18; ADR-0094 R22; ADR-0094 R24; ADR-0094 R25; ADR-0094 R27; ADR-0094 R29
Defers: ADR-0094 R20 to #175; ADR-0092 R7 to #203
```
