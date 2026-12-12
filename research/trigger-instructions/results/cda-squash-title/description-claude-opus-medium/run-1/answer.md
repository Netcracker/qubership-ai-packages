## 1. Commit message

Under this repository's squash setting, `main` keeps only the title and the trailers that whoever merges pastes in. The branch commit still gets a full message, because it is what the PR's commits tab shows and what lands if the setting changes. The repository's commit bodies use no Markdown, so the lead-ins below are plain text.

```text
feat(token): mark Kubernetes API server providers and check sub and namespace of their tokens

The trusted providers file of internal/token/keys could not mark a
provider as the service account token issuer of a Kubernetes API
server, so nothing in the token packages could tell a Kubernetes token
from a Keycloak one.

A provider now sets `kubernetes: true` and `tokenFile` and may not set
`issuer`. It takes its issuer from the `iss` of the token the kubelet
writes into the Pod. Such a provider has to list `audiences` and may
not set `allowMissingAud`. verify.Token.Kubernetes() reports the mark
of the provider whose key verified the token, and
namespaces.Allowlist.Admit checks the `kubernetes.io.namespace` claim
of every token from a marked provider.

ADR-0094 R1 needs the M2M mode, which keys does not read. It comes with
the change that wires these packages into the service.

User-visible changes.
A token from a marked provider whose `sub` does not start with `system:serviceaccount` is refused with TOKEN_SUBJECT_INVALID and `sub "<sub>" names no service account, and provider "<id>" issues only service account tokens`.
A Verifier without Admit refuses every token from a marked provider with TOKEN_NAMESPACE_NOT_ALLOWED.
Config.Validate refuses a provider without the mark whose id is `kubernetes` or whose address is an in-cluster name of the API server.

Not changed.
The packages are not wired into the service yet, so no request is handled differently.

Implements: ADR-0091 R6, R8, R10; ADR-0094 R4, R5, R6, R7, R8, R10, R11, R12, R13, R16, R17, R18, R22, R24, R25, R27, R29
Defers: ADR-0094 R20 to #175; ADR-0092 R7 to #203

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
```

## 2. Pull request title

```text
feat(token): mark Kubernetes API server providers and check sub and namespace of their tokens
```

`AGENTS.md` says this title becomes the whole squash message on `main`, so it names both checks. The branch commit's current subject names only the `sub` check. The title is 93 characters, which is under GitHub's limit of about 100.

## 3. Pull request description

```markdown
The trusted providers file of `internal/token/keys` cannot mark a provider as the service account token issuer of a Kubernetes API server, so nothing in the token packages can tell a Kubernetes token from a Keycloak one.

A provider now sets `kubernetes: true` and `tokenFile` and may not set `issuer`. It takes its issuer from the `iss` of the token the kubelet writes into the Pod. Such a provider has to list `audiences` and may not set `allowMissingAud`. `verify.Token.Kubernetes()` reports the mark of the provider whose key verified the token, and `namespaces.Allowlist.Admit` checks the `kubernetes.io.namespace` claim of every token from a marked provider. A `Verifier` without `Admit` refuses every such token with `TOKEN_NAMESPACE_NOT_ALLOWED`. A token from a marked provider whose `sub` does not start with `system:serviceaccount` is refused with `TOKEN_SUBJECT_INVALID` and `sub "<sub>" names no service account, and provider "<id>" issues only service account tokens`. `Config.Validate` refuses a provider without the mark whose id is `kubernetes` or whose address is an in-cluster name of the API server. The packages are not wired into the service yet, so no request is handled differently.

**Scope.** This pull request is stacked on #202, which sits on #201, and merges after both. ADR-0094 R20, the agent's own namespace for a topology without a composite, comes with #175, which is still open and also changes `internal/token/namespaces/namespaces.go`. ADR-0092 R7, the M2M rule, comes with #203. ADR-0094 R1 needs the M2M mode, which `keys` does not read, so it comes with the change that wires these packages into the service. That change has no pull request or issue yet. The squash keeps only the title, so whoever merges, please paste the two lines below into the body of the squash commit.

Implements: ADR-0091 R6, R8, R10; ADR-0094 R4, R5, R6, R7, R8, R10, R11, R12, R13, R16, R17, R18, R22, R24, R25, R27, R29
Defers: ADR-0094 R20 to #175; ADR-0092 R7 to #203

🤖 Generated with [Claude Code](https://claude.com/claude-code)
```

**Notes:**
- **ADR-0094 R1 is not in the `Defers:` line.** A deferred rule has to point at an existing issue or pull request, and the change that will bring R1 has neither yet. If you open an issue for wiring the packages into the service, add `; ADR-0094 R1 to #<n>` to both `Defers:` lines and remove the sentence in Scope that says no issue exists.
- **The description has no testing section.** CI already runs `go test ./...` and golangci-lint on every push, and your notes record no manual check.