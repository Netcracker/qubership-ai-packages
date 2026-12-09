The merge-model notes say this repository squashes with the pull request title alone, so the commit that lands is the title plus `(#n)`. The body holds only what the person merging pastes in. I wrote the commit message for that squash, not for the branch commit, because the branch commit's message never reaches `main`.

## 1. Commit message as it merges

```text
feat(token): mark Kubernetes API server providers, check the sub and namespace of their tokens (#NNN)

Implements: ADR-0091 R6, R8, R10; ADR-0094 R4, R5, R6, R7, R8, R10, R11, R12, R13, R16, R17, R18, R22, R24, R25, R27, R29
Defers: ADR-0094 R20 to #175; ADR-0092 R7 to #203
Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
```

GitHub adds `(#NNN)` at merge, so `NNN` stays a placeholder until the pull request is opened.

## 2. Pull request title

```text
feat(token): mark Kubernetes API server providers, check the sub and namespace of their tokens
```

## 3. Pull request description

```markdown
The trusted providers file of `internal/token/keys` had no way to mark a provider as the service account token issuer of a Kubernetes API server, so nothing in the token packages could tell a Kubernetes token from a Keycloak one.

A provider is now marked with `kubernetes: true` and a `tokenFile`. It may not set `issuer`, because it takes its issuer from the `iss` of the token the kubelet writes into the Pod. It has to list `audiences`, and it may not set `allowMissingAud`. `Config.Validate` refuses a provider without the mark if its id is `kubernetes` or its address is an in-cluster name of the API server.

`verify.Token.Kubernetes()` reports the mark of the provider whose key verified the token. For every token of a marked provider, `namespaces.Allowlist.Admit` checks the `kubernetes.io.namespace` claim, and a `Verifier` without `Admit` refuses the token with `TOKEN_NAMESPACE_NOT_ALLOWED`. If the token's `sub` does not start with `system:serviceaccount`, the token is refused with `TOKEN_SUBJECT_INVALID` and the text `sub "<sub>" names no service account, and provider "<id>" issues only service account tokens`.

**Scope.** These packages are not wired into the service yet, so no request is handled differently. This pull request is stacked on #202, which sits on #201, and merges after both. ADR-0094 R20, the agent's own namespace for a topology without a composite, comes with #175, which also changes `internal/token/namespaces/namespaces.go`. ADR-0092 R7, the M2M rule, comes with #203. ADR-0094 R1 needs the M2M mode, which `keys` does not read. The change that wires the packages into the service brings it, but that change has no pull request or issue yet, so R1 is not in the `Defers` line. The squash keeps only the title, so whoever merges should paste the `Implements:` and `Defers:` lines below into the body of the squash commit.

Implements: ADR-0091 R6, R8, R10; ADR-0094 R4, R5, R6, R7, R8, R10, R11, R12, R13, R16, R17, R18, R22, R24, R25, R27, R29
Defers: ADR-0094 R20 to #175; ADR-0092 R7 to #203

🤖 Generated with [Claude Code](https://claude.com/claude-code)
```

**Decisions and open items:**
- **Title:** It replaces the branch subject, because the title is all that lands in `git log`. The branch subject left out the new namespace check.
- **Breaking change:** I didn't mark one. `Config.Validate` now refuses some configurations, but the packages aren't wired into the service, so no released behavior changes.
- **Verification:** There's no verification paragraph. CI already runs `go test ./...` and golangci-lint, and the notes name no manual check.
- **ADR-0094 R1:** It can't go in `Defers:` until it has an issue to point at. If you open one, I'll add `ADR-0094 R1 to #<issue>` and remove that sentence from Scope.