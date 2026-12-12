**Merge model:** `AGENTS.md` and the history agree that this repository squash-merges with the pull request title as the whole message. That means the title becomes the subject on `main`, with `(#n)` appended. The branch commit's body does not survive the merge. The only part that lands besides the title is the `Implements:` and `Defers:` lines, if whoever merges pastes them in, and the Scope paragraph asks them to. The full commit message below is still worth having on the branch, because reviewers of the stack read it. Earlier bodies in this history have no Markdown, so the lead-in in the body has no asterisks.

## 1. Commit message

```text
feat(token): mark a provider as the Kubernetes API server and check the sub of its tokens

The trusted providers file of internal/token/keys could not mark a
provider as the service account token issuer of a Kubernetes API
server, so nothing in the token packages could tell a Kubernetes token
from a Keycloak one. The packages are not wired into the service yet,
so no request is handled differently.

A provider now sets `kubernetes: true` and `tokenFile`. It takes its
issuer from the `iss` of the token the kubelet writes into the Pod, so
it may not set `issuer`. It has to list `audiences` and may not set
`allowMissingAud`.

verify.Token.Kubernetes() reports the mark of the provider whose key
verified the token. namespaces.Allowlist.Admit checks the
kubernetes.io.namespace claim of every token of a marked provider.

User-visible changes.
A Verifier without Admit refuses every Kubernetes token with TOKEN_NAMESPACE_NOT_ALLOWED.
A Kubernetes token whose sub does not start with system:serviceaccount is refused with TOKEN_SUBJECT_INVALID and the text `sub "<sub>" names no service account, and provider "<id>" issues only service account tokens`.
Config.Validate refuses a provider without the mark whose id is kubernetes or whose address is an in-cluster name of the API server.

Implements: ADR-0091 R6, R8, R10; ADR-0094 R4, R5, R6, R7, R8, R10, R11, R12, R13, R16, R17, R18, R22, R24, R25, R27, R29
Defers: ADR-0094 R20 to #175; ADR-0092 R7 to #203
```

## 2. Pull request title

```text
feat(token): mark a provider as the Kubernetes API server and check the sub of its tokens
```

## 3. Pull request description

```markdown
The trusted providers file of `internal/token/keys` could not mark a provider as the service account token issuer of a Kubernetes API server, so nothing in the token packages could tell a Kubernetes token from a Keycloak one. The packages are not wired into the service yet, so no request is handled differently.

A provider now sets `kubernetes: true` and `tokenFile`. It takes its issuer from the `iss` of the token the kubelet writes into the Pod, so it may not set `issuer`. It has to list `audiences` and may not set `allowMissingAud`. `verify.Token.Kubernetes()` reports the mark of the provider whose key verified the token. `namespaces.Allowlist.Admit` checks the `kubernetes.io.namespace` claim of every token of a marked provider, and a `Verifier` without `Admit` refuses every Kubernetes token with `TOKEN_NAMESPACE_NOT_ALLOWED`. A Kubernetes token whose `sub` does not start with `system:serviceaccount` is refused with `TOKEN_SUBJECT_INVALID` and the text `sub "<sub>" names no service account, and provider "<id>" issues only service account tokens`. `Config.Validate` refuses a provider without the mark whose id is `kubernetes` or whose address is an in-cluster name of the API server.

**Scope.** This pull request is stacked on #202, which sits on #201, and merges after both. #175 is open and also changes `internal/token/namespaces/namespaces.go`. It brings ADR-0094 R20, the agent's own namespace for a topology without a composite. #203 brings ADR-0092 R7, the M2M rule. ADR-0094 R1 needs the M2M mode, which `keys` does not read, so the change that wires the packages into the service brings it. That change has no issue or pull request yet, so R1 is not in the `Defers` line. The squash keeps only the title, so whoever merges should paste the two lines below into the body of the squash commit.

Implements: ADR-0091 R6, R8, R10; ADR-0094 R4, R5, R6, R7, R8, R10, R11, R12, R13, R16, R17, R18, R22, R24, R25, R27, R29
Defers: ADR-0094 R20 to #175; ADR-0092 R7 to #203
```

**Before merging:**
- **ADR-0094 R1:** This rule has no issue or pull request yet, so I left it out of `Defers` rather than invent a number. If you open an issue for the wiring change, add `ADR-0094 R1 to #<n>` to the `Defers` line in both the commit and the description, and drop the sentence that says it has none.
- **Title wording:** I changed "mark the Kubernetes API server as a provider" to "mark a provider as the Kubernetes API server" in the title and subject. The mark goes on the provider, not on the server.
- **Config checks:** The notes say a marked provider "may not set" `issuer` or `allowMissingAud` and "has to list" `audiences`. They don't give the error that rejects such a config, so I kept those rules in the prose and left them off the outcome lines.