**1. Commit message**

```text
feat(token): mark the Kubernetes API server as a provider and check the sub of its tokens

The trusted providers file of internal/token/keys cannot mark a provider
as the service account token issuer of a Kubernetes API server, so
nothing in the token packages can tell a Kubernetes token from a
Keycloak one.

Let a provider carry that mark as `kubernetes: true`, and have
verify.Token.Kubernetes() report the mark of the provider whose key
verified the token. A marked provider takes its issuer from the `iss` of
the token that the kubelet writes into the Pod, read from `tokenFile`.

User-visible changes.
A provider with `kubernetes: true` sets `tokenFile` and lists `audiences`, and may not set `issuer` or `allowMissingAud`.
Config.Validate refuses a provider without `kubernetes: true` whose id is `kubernetes` or whose address is an in-cluster name of the API server.
namespaces.Allowlist.Admit checks the `kubernetes.io.namespace` claim of every token of a marked provider.
A Verifier without `Admit` refuses every Kubernetes token with TOKEN_NAMESPACE_NOT_ALLOWED.
A Kubernetes token whose `sub` does not start with `system:serviceaccount` is refused with TOKEN_SUBJECT_INVALID: `sub "<sub>" names no service account, and provider "<id>" issues only service account tokens`

Not changed.
No request is handled differently, because these packages are not wired into the service yet.

Implements: ADR-0091 R6; ADR-0091 R8; ADR-0091 R10; ADR-0094 R4; ADR-0094 R5; ADR-0094 R6; ADR-0094 R7; ADR-0094 R8; ADR-0094 R10; ADR-0094 R11; ADR-0094 R12; ADR-0094 R13; ADR-0094 R16; ADR-0094 R17; ADR-0094 R18; ADR-0094 R22; ADR-0094 R24; ADR-0094 R25; ADR-0094 R27; ADR-0094 R29
Defers: ADR-0092 R7 to #203; ADR-0094 R20 to #175
```

**2. Pull request title**

```text
feat(token): mark the Kubernetes API server as a provider and check the sub of its tokens
```

**3. Pull request description**

````markdown
The trusted providers file of `internal/token/keys` cannot mark a provider as the service account token issuer of a Kubernetes API server, so nothing in the token packages can tell a Kubernetes token from a Keycloak one.

A provider now carries that mark as `kubernetes: true`, and `verify.Token.Kubernetes()` reports the mark of the provider whose key verified the token. A marked provider sets `tokenFile` and takes its issuer from the `iss` of the token that the kubelet writes into the Pod, so it may not set `issuer`. It also has to list `audiences` and may not set `allowMissingAud`. `Config.Validate` refuses an unmarked provider whose id is `kubernetes` or whose address is an in-cluster name of the API server.

`namespaces.Allowlist.Admit` checks the `kubernetes.io.namespace` claim of every token of a marked provider, and a `Verifier` without `Admit` refuses every Kubernetes token with `TOKEN_NAMESPACE_NOT_ALLOWED`. A Kubernetes token whose `sub` does not start with `system:serviceaccount` is refused with `TOKEN_SUBJECT_INVALID`: `sub "<sub>" names no service account, and provider "<id>" issues only service account tokens`.

**Scope.** No request is handled differently, because these packages are not wired into the service yet. This PR is stacked on #202, which sits on #201, and merges after both. The open #175 also changes `internal/token/namespaces/namespaces.go` and brings ADR-0094 R20, the agent's own namespace for a topology without a composite. ADR-0092 R7, the M2M rule, comes with #203. ADR-0094 R1 is also left out: it needs the M2M mode, which `keys` does not read. The change that wires the packages into the service brings it, and that change has no pull request or issue yet.

Implements: ADR-0091 R6; ADR-0091 R8; ADR-0091 R10; ADR-0094 R4; ADR-0094 R5; ADR-0094 R6; ADR-0094 R7; ADR-0094 R8; ADR-0094 R10; ADR-0094 R11; ADR-0094 R12; ADR-0094 R13; ADR-0094 R16; ADR-0094 R17; ADR-0094 R18; ADR-0094 R22; ADR-0094 R24; ADR-0094 R25; ADR-0094 R27; ADR-0094 R29
Defers: ADR-0092 R7 to #203; ADR-0094 R20 to #175
````
