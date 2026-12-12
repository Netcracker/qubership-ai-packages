### Commit message at merge

```text
feat(token): identify Kubernetes providers and check token subjects

Implements: ADR-0091 R6, R8, R10; ADR-0094 R4, R5, R6, R7, R8, R10, R11, R12, R13, R16, R17, R18, R22, R24, R25, R27, R29
Defers: ADR-0094 R20 to #175; ADR-0092 R7 to #203
```

### Pull request title

```text
feat(token): identify Kubernetes providers and check token subjects
```

### Pull request description

The trusted providers file cannot identify a provider as a Kubernetes API server service account token issuer, so the token packages cannot distinguish its tokens from Keycloak tokens.

A provider can now set `kubernetes: true` and `tokenFile`. Its issuer comes from the `iss` claim of the token written by the kubelet into the Pod; it cannot set `issuer`. It must list `audiences` and cannot set `allowMissingAud`.

**User-visible changes.**

- `verify.Token.Kubernetes()` reports whether the provider whose key verified the token is marked as Kubernetes.
- `namespaces.Allowlist.Admit` checks the `kubernetes.io.namespace` claim of every token from a marked provider.
- A `Verifier` without `Admit` refuses every Kubernetes token with `TOKEN_NAMESPACE_NOT_ALLOWED`.
- A Kubernetes token whose `sub` does not start with `system:serviceaccount` is refused with `TOKEN_SUBJECT_INVALID` and `sub "<sub>" names no service account, and provider "<id>" issues only service account tokens`.
- `Config.Validate` refuses an unmarked provider whose ID is `kubernetes` or whose address is an in-cluster API server name.

**Scope.** The affected packages are not wired into the service yet, so this change does not alter request handling. This branch is stacked on #202, which is stacked on #201; it merges after both.

ADR-0094 R20, the agent’s own namespace for a topology without a composite, is deferred to #175, which also changes `internal/token/namespaces/namespaces.go`. ADR-0092 R7, the M2M rule, is deferred to #203. ADR-0094 R1 depends on the M2M mode, which `keys` does not read; the service wiring change must bring it, and that change has no pull request or issue yet.

Please paste the trailers below into the squash commit body when merging.

Implements: ADR-0091 R6, R8, R10; ADR-0094 R4, R5, R6, R7, R8, R10, R11, R12, R13, R16, R17, R18, R22, R24, R25, R27, R29  
Defers: ADR-0094 R20 to #175; ADR-0092 R7 to #203

---

Please open an issue for the service wiring that brings ADR-0094 R1, then add `ADR-0094 R1 to #<issue>` to both `Defers:` lines before merging.

The [change-description-authoring skill](/private/tmp/claude-501/s/431005250933/scratchpad/ab/trigger-ab-cda-squash-title-ug41vf6p/home/.agents/skills/change-description-authoring/SKILL.md) requires each deferred rule’s trailer to reference an existing issue or pull request: “Where neither exists, ask the user to open an issue.” It also says to leave that rule out of the trailers until one exists.