## 1. Commit message

````text
feat(token): mark Kubernetes providers and check namespace and sub

The trusted providers file of internal/token/keys cannot mark a
provider as the service account token issuer of a Kubernetes API
server, so nothing in the token packages can tell a Kubernetes token
from a Keycloak one.

A provider now carries that mark as `kubernetes: true` and sets
`tokenFile`. It takes its issuer from the `iss` of the token that the
kubelet writes into the Pod, so it may not set `issuer`.
verify.Token.Kubernetes() reports the mark of the provider whose key
verified the token.

User-visible changes.
A provider with `kubernetes: true` must list `audiences` and may not set `issuer` or `allowMissingAud`.
Config.Validate refuses a provider without the mark whose id is `kubernetes` or whose address is an in-cluster name of the API server.
namespaces.Allowlist.Admit checks the `kubernetes.io.namespace` claim of every token of a marked provider.
A Verifier without Admit refuses every Kubernetes token with TOKEN_NAMESPACE_NOT_ALLOWED.
A Kubernetes token whose `sub` does not start with `system:serviceaccount` is refused with TOKEN_SUBJECT_INVALID: `sub "<sub>" names no service account, and provider "<id>" issues only service account tokens`

Not changed.
The service does not use these packages yet, so no request is handled differently.

Implements: ADR-0091 R6; ADR-0091 R8; ADR-0091 R10; ADR-0094 R4; ADR-0094 R5; ADR-0094 R6; ADR-0094 R7; ADR-0094 R8; ADR-0094 R10; ADR-0094 R11; ADR-0094 R12; ADR-0094 R13; ADR-0094 R16; ADR-0094 R17; ADR-0094 R18; ADR-0094 R22; ADR-0094 R24; ADR-0094 R25; ADR-0094 R27; ADR-0094 R29
Defers: ADR-0094 R20 to #175; ADR-0092 R7 to #203
````

## 2. Pull request title

```text
feat(token): mark Kubernetes API server providers and check the namespace and sub of their tokens
```

## 3. Pull request description

````markdown
The trusted providers file of `internal/token/keys` cannot mark a provider as the service account token issuer of a Kubernetes API server, so nothing in the token packages can tell a Kubernetes token from a Keycloak one.

A provider now carries that mark as `kubernetes: true` and sets `tokenFile`. It takes its issuer from the `iss` of the token that the kubelet writes into the Pod, so it may not set `issuer`. It must also list `audiences` and may not set `allowMissingAud`. `Config.Validate` refuses a provider without the mark whose id is `kubernetes` or whose address is an in-cluster name of the API server.

`verify.Token.Kubernetes()` reports the mark of the provider whose key verified the token. `namespaces.Allowlist.Admit` checks the `kubernetes.io.namespace` claim of every token of a marked provider, and a `Verifier` without `Admit` refuses every Kubernetes token with `TOKEN_NAMESPACE_NOT_ALLOWED`. A Kubernetes token whose `sub` does not start with `system:serviceaccount` is refused with `TOKEN_SUBJECT_INVALID` and this text:

```text
sub "<sub>" names no service account, and provider "<id>" issues only service account tokens
```

**Scope.** The service does not use these packages yet, so no request is handled differently. This pull request is stacked on #202, which is stacked on #201, and merges after both.

- The agent's own namespace for a topology without a composite (ADR-0094 R20) comes with #175, which also changes `internal/token/namespaces/namespaces.go`.
- The M2M rule (ADR-0092 R7) comes with #203.
- ADR-0094 R1 needs the M2M mode, which `keys` does not read. The change that wires the packages into the service brings it; that change has no pull request or issue yet.

The squash commit keeps only the title, so whoever merges, please paste the `Implements:` and `Defers:` lines below into its body.

Implements: ADR-0091 R6; ADR-0091 R8; ADR-0091 R10; ADR-0094 R4; ADR-0094 R5; ADR-0094 R6; ADR-0094 R7; ADR-0094 R8; ADR-0094 R10; ADR-0094 R11; ADR-0094 R12; ADR-0094 R13; ADR-0094 R16; ADR-0094 R17; ADR-0094 R18; ADR-0094 R22; ADR-0094 R24; ADR-0094 R25; ADR-0094 R27; ADR-0094 R29
Defers: ADR-0094 R20 to #175; ADR-0092 R7 to #203
````
