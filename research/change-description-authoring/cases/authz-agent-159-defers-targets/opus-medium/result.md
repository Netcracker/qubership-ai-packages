## Commit message

```text
feat(token): mark Kubernetes providers and check the sub and namespace of their tokens

The trusted providers file of internal/token/keys cannot mark a provider
as the service account token issuer of a Kubernetes API server. Nothing
in the token packages can therefore tell a Kubernetes token from a
Keycloak one.

A provider can now set kubernetes: true together with tokenFile. It takes
its issuer from the iss of the token that the kubelet writes into the
Pod, so it may not set issuer. It has to list audiences and may not set
allowMissingAud.

verify.Token.Kubernetes() reports the mark of the provider whose key
verified the token. namespaces.Allowlist.Admit uses the mark to check the
kubernetes.io.namespace claim of every token of such a provider.

ADR-0094 R1 is not covered: it needs the M2M mode, which keys does not
read.

User-visible changes.
A Kubernetes token whose sub does not start with system:serviceaccount is refused with TOKEN_SUBJECT_INVALID and the text: sub "<sub>" names no service account, and provider "<id>" issues only service account tokens
A Verifier without Admit refuses every Kubernetes token with TOKEN_NAMESPACE_NOT_ALLOWED.
Config.Validate refuses a provider without the mark whose id is kubernetes or whose address is an in-cluster name of the API server.

Not changed.
The service handles every request as before, because these packages are not wired into it yet.

Implements: ADR-0091 R6; ADR-0091 R8; ADR-0091 R10; ADR-0094 R4; ADR-0094 R5; ADR-0094 R6; ADR-0094 R7; ADR-0094 R8; ADR-0094 R10; ADR-0094 R11; ADR-0094 R12; ADR-0094 R13; ADR-0094 R16; ADR-0094 R17; ADR-0094 R18; ADR-0094 R22; ADR-0094 R24; ADR-0094 R25; ADR-0094 R27; ADR-0094 R29
Defers: ADR-0094 R20 to #175; ADR-0092 R7 to #203
```

## Pull request title

```text
feat(token): mark Kubernetes providers and check the sub and namespace of their tokens
```

## Pull request description

```markdown
The trusted providers file of `internal/token/keys` cannot mark a provider as the service account token issuer of a Kubernetes API server. Nothing in the token packages can therefore tell a Kubernetes token from a Keycloak one.

A provider can now set `kubernetes: true` together with `tokenFile`. It takes its issuer from the `iss` of the token that the kubelet writes into the Pod, so it may not set `issuer`. It has to list `audiences` and may not set `allowMissingAud`. `Config.Validate` refuses a provider without the mark whose id is `kubernetes` or whose address is an in-cluster name of the API server.

`verify.Token.Kubernetes()` reports the mark of the provider whose key verified the token, and two checks apply to the tokens of a marked provider:

- **Subject:** a token whose `sub` does not start with `system:serviceaccount` is refused with `TOKEN_SUBJECT_INVALID` and the text `sub "<sub>" names no service account, and provider "<id>" issues only service account tokens`.
- **Namespace:** `namespaces.Allowlist.Admit` checks the `kubernetes.io.namespace` claim of every such token. A `Verifier` without `Admit` refuses every Kubernetes token with `TOKEN_NAMESPACE_NOT_ALLOWED`.

The packages are not wired into the service yet, so no request is handled differently.

**Scope.** This pull request is stacked on #202, which sits on #201, and merges after both. Three rules are intentionally left out:

- ADR-0094 R20, the agent's own namespace for a topology without a composite, comes with #175. That pull request is open and also changes `internal/token/namespaces/namespaces.go`.
- ADR-0092 R7, the M2M rule, comes with #203, which is open.
- ADR-0094 R1 needs the M2M mode, which `keys` does not read. It belongs to the change that wires the packages into the service. That change has no issue or pull request yet, so `Defers:` does not list the rule.

Implements: ADR-0091 R6; ADR-0091 R8; ADR-0091 R10; ADR-0094 R4; ADR-0094 R5; ADR-0094 R6; ADR-0094 R7; ADR-0094 R8; ADR-0094 R10; ADR-0094 R11; ADR-0094 R12; ADR-0094 R13; ADR-0094 R16; ADR-0094 R17; ADR-0094 R18; ADR-0094 R22; ADR-0094 R24; ADR-0094 R25; ADR-0094 R27; ADR-0094 R29
Defers: ADR-0094 R20 to #175; ADR-0092 R7 to #203
```
