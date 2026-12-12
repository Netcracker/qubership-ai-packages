Here are the three pieces. The squash message is the PR title alone, so the commit body below never reaches `git log`. I wrote it in full anyway, so it still holds up if the setting changes.

## 1. Commit message

````text
feat(token): mark Kubernetes providers, check their token sub and namespace

The trusted providers file of internal/token/keys cannot mark a provider
as the service account token issuer of a Kubernetes API server, so
nothing in the token packages can tell a Kubernetes token from a
Keycloak one.

A provider now sets `kubernetes: true` and `tokenFile`. It takes its
issuer from the `iss` of the token the kubelet writes into the Pod, so
it may not set `issuer`. It has to list `audiences` and may not set
`allowMissingAud`. verify.Token.Kubernetes() reports the mark of the
provider whose key verified the token, and namespaces.Allowlist.Admit
checks the `kubernetes.io.namespace` claim of every token of a marked
provider. A provider marked this way issues only service account
tokens, so a token whose `sub` names no service account is refused.

User-visible changes.
A Kubernetes token whose `sub` does not start with `system:serviceaccount` is refused with `TOKEN_SUBJECT_INVALID` and the text `sub "<sub>" names no service account, and provider "<id>" issues only service account tokens`.
A Verifier without Admit refuses every Kubernetes token with `TOKEN_NAMESPACE_NOT_ALLOWED`.
Config.Validate refuses a provider without the mark whose id is `kubernetes` or whose address is an in-cluster name of the API server.

The packages are not wired into the service yet, so no request is
handled differently.

Implements: ADR-0091 R6, R8, R10; ADR-0094 R4, R5, R6, R7, R8, R10, R11, R12, R13, R16, R17, R18, R22, R24, R25, R27, R29
Defers: ADR-0094 R20 to #175; ADR-0092 R7 to #203
````

## 2. Pull request title

```text
feat(token): mark Kubernetes providers, check their token sub and namespace
```

## 3. Pull request description

````markdown
The trusted providers file of `internal/token/keys` cannot mark a provider as the service account token issuer of a Kubernetes API server, so nothing in the token packages can tell a Kubernetes token from a Keycloak one.

A provider now sets `kubernetes: true` and `tokenFile`. It takes its issuer from the `iss` of the token the kubelet writes into the Pod, so it may not set `issuer`. It has to list `audiences` and may not set `allowMissingAud`. `verify.Token.Kubernetes()` reports the mark of the provider whose key verified the token, and `namespaces.Allowlist.Admit` checks the `kubernetes.io.namespace` claim of every token of a marked provider. Because such a provider issues only service account tokens, a token whose `sub` names no service account is refused.

Three outcomes are new:

- A Kubernetes token whose `sub` does not start with `system:serviceaccount` is refused with `TOKEN_SUBJECT_INVALID` and the text `sub "<sub>" names no service account, and provider "<id>" issues only service account tokens`.
- A `Verifier` without `Admit` refuses every Kubernetes token with `TOKEN_NAMESPACE_NOT_ALLOWED`.
- `Config.Validate` refuses a provider without the mark whose id is `kubernetes` or whose address is an in-cluster name of the API server.

The packages are not wired into the service yet, so no request is handled differently.

**Scope.** This pull request is stacked on #202, which sits on #201, and merges after them.

Three rules are left out:

- ADR-0094 R20, the agent's own namespace for a topology without a composite, comes with #175. That pull request also changes `internal/token/namespaces/namespaces.go`, so the two overlap in that file.
- ADR-0092 R7, the M2M rule, comes with #203.
- ADR-0094 R1 needs the M2M mode, which `keys` does not read. The change that wires the packages into the service brings it, and that change has no pull request or issue yet, so R1 is not in `Defers`.

The squash keeps only the title. Whoever merges: please paste the two lines below into the body of the squash commit.

Implements: ADR-0091 R6, R8, R10; ADR-0094 R4, R5, R6, R7, R8, R10, R11, R12, R13, R16, R17, R18, R22, R24, R25, R27, R29
Defers: ADR-0094 R20 to #175; ADR-0092 R7 to #203
````

**Before merging**

- ADR-0094 R1 has no `Defers` target yet. Please open an issue for the wiring change so R1 can go into `Defers`. I did not invent a number.
- I left out a Verification section. The notes carry nothing beyond the diff and CI, which runs `go test ./...` and golangci-lint.
- I did not mark the new `Config.Validate` refusal as a break. The notes say the packages are unwired, and no deployed config goes through it yet. If you know a released consumer of the providers file, say so and I will move that line into a `**Breaking changes.**` lead.