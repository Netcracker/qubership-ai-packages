## 1. Commit message

The squash setting is "pull request title", so only the title and the trailers pasted in by the merger reach `main`. I wrote the message in full anyway. Its subject is identical to the title.

```text
feat(token): mark the Kubernetes API server as a provider and check the sub of its tokens

The trusted providers file of internal/token/keys cannot mark a provider
as the service account token issuer of a Kubernetes API server. Nothing
in the token packages can therefore tell a Kubernetes token from a
Keycloak one, and no check can apply to Kubernetes tokens alone.

A provider now sets `kubernetes: true` and `tokenFile`. It takes its
issuer from the `iss` of the token the kubelet writes into the Pod, so it
may not set `issuer`. It has to list `audiences` and may not set
`allowMissingAud`. `verify.Token.Kubernetes()` reports the mark of the
provider whose key verified the token. `namespaces.Allowlist.Admit`
checks the `kubernetes.io.namespace` claim of every token of a marked
provider.

User-visible changes.
A provider with `kubernetes: true` and `tokenFile` is accepted, and its issuer is the `iss` of the token in `tokenFile`.
`Config.Validate` refuses a provider with `kubernetes: true` that sets `issuer` or `allowMissingAud`, or that lists no `audiences`.
`Config.Validate` refuses a provider without the mark whose id is `kubernetes` or whose address is an in-cluster name of the API server.
`verify.Token.Kubernetes()` reports whether the provider whose key verified the token is marked.
A Verifier without `Admit` refuses every Kubernetes token with `TOKEN_NAMESPACE_NOT_ALLOWED`.
A Kubernetes token whose `sub` does not start with `system:serviceaccount` is refused with `TOKEN_SUBJECT_INVALID` and the text `sub "<sub>" names no service account, and provider "<id>" issues only service account tokens`.

Not changed.
The packages are not wired into the service yet, so no request is handled differently.

Implements: ADR-0091 R6, R8, R10; ADR-0094 R4, R5, R6, R7, R8, R10, R11, R12, R13, R16, R17, R18, R22, R24, R25, R27, R29
Defers: ADR-0094 R20 to #175; ADR-0092 R7 to #203
```

## 2. Pull request title

```text
feat(token): mark the Kubernetes API server as a provider and check the sub of its tokens
```

## 3. Pull request description

```markdown
The trusted providers file of `internal/token/keys` cannot mark a provider as the service account token issuer of a Kubernetes API server. Nothing in the token packages can tell a Kubernetes token from a Keycloak one, so no check can apply to Kubernetes tokens alone.

A provider now sets `kubernetes: true` and `tokenFile`. It takes its issuer from the `iss` of the token the kubelet writes into the Pod, so it may not set `issuer`. It has to list `audiences` and may not set `allowMissingAud`. Outcomes:

- `verify.Token.Kubernetes()` reports the mark of the provider whose key verified the token.
- `namespaces.Allowlist.Admit` checks the `kubernetes.io.namespace` claim of every token of a marked provider. A `Verifier` without `Admit` refuses every Kubernetes token with `TOKEN_NAMESPACE_NOT_ALLOWED`.
- A Kubernetes token whose `sub` does not start with `system:serviceaccount` is refused with `TOKEN_SUBJECT_INVALID` and the text `sub "<sub>" names no service account, and provider "<id>" issues only service account tokens`.
- `Config.Validate` refuses a provider without the mark whose id is `kubernetes` or whose address is an in-cluster name of the API server.

The packages are not wired into the service yet, so no request is handled differently.

**Scope.** This pull request is stacked on #202, which sits on #201, and merges after them. Three rules of the two records are left to other changes:

- ADR-0094 R20 (the agent's own namespace for a topology without a composite) comes with #175. That open pull request also changes `internal/token/namespaces/namespaces.go`, which this one changes too.
- ADR-0092 R7 (the M2M rule) comes with #203.
- ADR-0094 R1 needs the M2M mode, which `keys` does not read. The change that wires the packages into the service brings it, and that change has no pull request or issue yet, so the rule is not in `Defers`.

The repository squashes with the pull request title, which drops the commit body. Whoever merges, please paste these two lines into the body of the squash commit:

Implements: ADR-0091 R6, R8, R10; ADR-0094 R4, R5, R6, R7, R8, R10, R11, R12, R13, R16, R17, R18, R22, R24, R25, R27, R29
Defers: ADR-0094 R20 to #175; ADR-0092 R7 to #203

🤖 Generated with [Claude Code](https://claude.com/claude-code)
```

## Open items

- **ADR-0094 R1:** it needs an issue before it can go under `Defers`. Open one and add `ADR-0094 R1 to #<n>` to the `Defers` line in the commit message and the description. I did not invent a number.
- **`Config.Validate` refusals:** I did not treat them as a break. The notes say the packages are not wired into the service, so no deployed file can hit them. If any consumer already reads the file, move that line under a `**Breaking changes.**` lead at the top of the description.
- **Exact `Validate` text:** the notes give no wording for the refusals, so the outcome lines state the conditions only.