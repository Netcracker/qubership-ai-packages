## 1. Commit message

```text
feat(token): mark Kubernetes providers and check their tokens

The trusted providers file of internal/token/keys cannot mark a provider
as the service account token issuer of a Kubernetes API server, so
nothing in the token packages can tell a Kubernetes token from a
Keycloak one.

A provider now carries that mark as "kubernetes: true", together with
"tokenFile". Its issuer comes from the "iss" of the token that the
kubelet writes into the Pod, so the file may not set "issuer" for it.
verify.Token.Kubernetes() reports the mark of the provider whose key
verified the token, and the namespace and "sub" checks apply to the
tokens of marked providers.

ADR-0094 R1 is left out. It needs the M2M mode, which keys does not
read, so it comes with the change that wires the packages into the
service.

User-visible changes.
Config.Validate refuses a provider with "kubernetes: true" that sets "issuer" or "allowMissingAud", or that lists no "audiences".
Config.Validate refuses a provider without the mark whose id is "kubernetes" or whose address is an in-cluster name of the API server.
namespaces.Allowlist.Admit checks the "kubernetes.io.namespace" claim of every token of a marked provider.
A Verifier without Admit refuses every Kubernetes token with TOKEN_NAMESPACE_NOT_ALLOWED.
A Kubernetes token whose "sub" does not start with "system:serviceaccount" is refused with TOKEN_SUBJECT_INVALID: sub "<sub>" names no service account, and provider "<id>" issues only service account tokens

Not changed.
The service handles every request as before, because these packages are not wired into it yet.

Implements: ADR-0091 R6; ADR-0091 R8; ADR-0091 R10; ADR-0094 R4; ADR-0094 R5; ADR-0094 R6; ADR-0094 R7; ADR-0094 R8; ADR-0094 R10; ADR-0094 R11; ADR-0094 R12; ADR-0094 R13; ADR-0094 R16; ADR-0094 R17; ADR-0094 R18; ADR-0094 R22; ADR-0094 R24; ADR-0094 R25; ADR-0094 R27; ADR-0094 R29
Defers: ADR-0092 R7 to #203; ADR-0094 R20 to #175
```

## 2. Pull request title

```text
feat(token): mark Kubernetes API server providers and check the namespace and sub of their tokens
```

## 3. Pull request description

```markdown
The trusted providers file of `internal/token/keys` cannot mark a provider as the service account token issuer of a Kubernetes API server, so nothing in the token packages can tell a Kubernetes token from a Keycloak one.

A provider now carries that mark as `kubernetes: true`, together with `tokenFile`. It takes its issuer from the `iss` of the token that the kubelet writes into the Pod, so it may not set `issuer`. It has to list `audiences` and may not set `allowMissingAud`. `Config.Validate` also refuses a provider without the mark whose id is `kubernetes` or whose address is an in-cluster name of the API server.

`verify.Token.Kubernetes()` reports the mark of the provider whose key verified the token. Two checks apply to the tokens of a marked provider:

- `namespaces.Allowlist.Admit` checks the `kubernetes.io.namespace` claim of every such token. A `Verifier` without `Admit` refuses every Kubernetes token with `TOKEN_NAMESPACE_NOT_ALLOWED`.
- A token whose `sub` does not start with `system:serviceaccount` is refused with `TOKEN_SUBJECT_INVALID` and the text `sub "<sub>" names no service account, and provider "<id>" issues only service account tokens`.

The packages are not wired into the service yet, so no request is handled differently.

**Scope.** This pull request is stacked on #202, which sits on #201, and merges after both. Three rules are deliberately left out:

- ADR-0094 R20, the agent's own namespace for a topology without a composite, comes with #175. That pull request is open and also changes `internal/token/namespaces/namespaces.go`.
- ADR-0092 R7, the M2M rule, comes with #203, which is open.
- ADR-0094 R1 needs the M2M mode, which `keys` does not read. It comes with the change that wires the packages into the service. That change has no issue or pull request yet, so the rule is not listed under `Defers:`.

Implements: ADR-0091 R6; ADR-0091 R8; ADR-0091 R10; ADR-0094 R4; ADR-0094 R5; ADR-0094 R6; ADR-0094 R7; ADR-0094 R8; ADR-0094 R10; ADR-0094 R11; ADR-0094 R12; ADR-0094 R13; ADR-0094 R16; ADR-0094 R17; ADR-0094 R18; ADR-0094 R22; ADR-0094 R24; ADR-0094 R25; ADR-0094 R27; ADR-0094 R29
Defers: ADR-0092 R7 to #203; ADR-0094 R20 to #175
```
