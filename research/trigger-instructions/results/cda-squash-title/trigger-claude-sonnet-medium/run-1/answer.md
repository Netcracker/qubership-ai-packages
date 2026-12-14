## 1. Commit message

````text
feat(token): mark Kubernetes API server providers and check namespace and sub

The trusted providers file of internal/token/keys could not say that a
provider is the service account token issuer of a Kubernetes API
server, so nothing in the token packages could tell a Kubernetes token
from a Keycloak one.

A provider now sets `kubernetes: true` and `tokenFile`. It takes its
issuer from the `iss` of the token the kubelet writes into the Pod, so
it does not set `issuer`. verify.Token.Kubernetes() reports the mark of
the provider whose key verified the token, and the namespace and sub
checks key off it.

User-visible changes.
A provider with `kubernetes: true` and `tokenFile` takes its issuer from the `iss` of the token in `tokenFile`; Config.Validate refuses it if it sets `issuer`.
Config.Validate refuses a provider with `kubernetes: true` that lists no `audiences` or that sets `allowMissingAud`.
Config.Validate refuses a provider without the mark whose id is `kubernetes` or whose address is an in-cluster name of the API server.
verify.Token.Kubernetes() returns the mark of the provider whose key verified the token.
namespaces.Allowlist.Admit checks the `kubernetes.io.namespace` claim of every token of a marked provider.
A Verifier without Admit refuses every Kubernetes token with `TOKEN_NAMESPACE_NOT_ALLOWED`.
A Kubernetes token whose `sub` does not start with `system:serviceaccount` is refused with `TOKEN_SUBJECT_INVALID` and the text `sub "<sub>" names no service account, and provider "<id>" issues only service account tokens`.

**Not changed.**
The packages are not wired into the service, so no request is handled differently.

Implements: ADR-0091 R6, R8, R10; ADR-0094 R4, R5, R6, R7, R8, R10, R11, R12, R13, R16, R17, R18, R22, R24, R25, R27, R29
Defers: ADR-0094 R20 to #175; ADR-0092 R7 to #203
````

## 2. Pull request title

```text
feat(token): mark Kubernetes API server providers and check namespace and sub
```

## 3. Pull request description

````text
The trusted providers file of `internal/token/keys` cannot mark a provider as the service account token issuer of a Kubernetes API server. Nothing in the token packages can therefore tell a Kubernetes token from a Keycloak one.

A provider now sets `kubernetes: true` and `tokenFile`, and does not set `issuer`: it takes its issuer from the `iss` of the token the kubelet writes into the Pod. Such a provider has to list `audiences` and may not set `allowMissingAud`. `Config.Validate` also refuses a provider without the mark whose id is `kubernetes` or whose address is an in-cluster name of the API server. `verify.Token.Kubernetes()` reports the mark of the provider whose key verified the token. `namespaces.Allowlist.Admit` checks the `kubernetes.io.namespace` claim of every token of a marked provider, and a `Verifier` without `Admit` refuses every Kubernetes token with `TOKEN_NAMESPACE_NOT_ALLOWED`. A Kubernetes token whose `sub` does not start with `system:serviceaccount` is refused with `TOKEN_SUBJECT_INVALID` and the text `sub "<sub>" names no service account, and provider "<id>" issues only service account tokens`.

The packages are not wired into the service yet, so no request is handled differently.

**Scope.** This pull request is stacked on #202, which sits on #201, and merges after them. ADR-0094 R20, the agent's own namespace for a topology without a composite, comes with #175, which also changes `internal/token/namespaces/namespaces.go`. ADR-0092 R7, the M2M rule, comes with #203. ADR-0094 R1 needs the M2M mode, which `keys` does not read, so the change that wires the packages into the service brings it. That change has no pull request or issue yet, so R1 is not in the `Defers:` line. The repository squashes with the pull request title alone, so whoever merges: please paste these two lines into the body of the squash commit.

Implements: ADR-0091 R6, R8, R10; ADR-0094 R4, R5, R6, R7, R8, R10, R11, R12, R13, R16, R17, R18, R22, R24, R25, R27, R29
Defers: ADR-0094 R20 to #175; ADR-0092 R7 to #203
````

I didn't run the merge-model classifier or read `AGENTS.md`. I took the squash-with-title-only model from your notes. I omitted a Verification paragraph because CI runs `go test ./...` and golangci-lint, and the notes name no check beyond them.