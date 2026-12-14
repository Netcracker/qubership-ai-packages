## Request 1

### File: docs/adr/0012-keep-http-imports-out-of-token-packages.md

````markdown
# Keep imports of the HTTP server and `net/http` out of token packages

## Status

Accepted

<!-- markdownlint-disable MD001 -->
#### Date

`<acceptance date>`

#### Owner

@example-architect

#### Participants and approvers

Architect @example-architect approves R1 and R2.
<!-- markdownlint-enable MD001 -->

## Context

The service verifies tokens before policy evaluation. The planned `tokencheck` command will verify tokens offline.

## Decision

We will keep direct imports of HTTP server packages and `net/http` out of token packages.

### Terms

- **Token package** means a Go package in `internal/token/` or any of its subdirectories.
- **HTTP server package** means the Go package at import path `example/token-gate/internal/http` or any package whose import path starts with `example/token-gate/internal/http/`.

### Rules

#### Token package imports

- **R1** (`token`). A token package must not directly import an HTTP server package.
- **R2** (`token`). A token package must not directly import `net/http`.

### Confirmation

- **R1** is checked by the depguard rule `token-no-http` in `.golangci.yml`, which rejects direct imports of HTTP server packages from token packages.
- **R2** is checked by the same rule, which rejects direct imports of `net/http` from token packages.

The CI workflow in `.github/workflows/ci.yml` runs golangci-lint on every pull request.

### Justification

`tokencheck` needs to build token verification without compiling the service's HTTP server. R1 keeps direct dependencies on the server out of token packages. R2 keeps those packages from depending directly on Go's HTTP API.

### Alternatives considered

- **A1. Import helpers from HTTP server packages.** R1 excludes this option because those imports bring server code into the token build.
- **A2. Use `net/http` status constants in token verification results.** R2 excludes this option because the constants introduce an HTTP dependency into token verification.

## Consequences

### Negative

- Reusing a helper that lives in an HTTP server package from token code requires moving the shared implementation to a package both can import (R1).
````

### File: docs/adr/README.md

````markdown
# Architecture decision records

## Layers

Paths are relative to the repository root. Tests beside their code belong to the same layer as that code.

| Layer | Paths |
| --- | --- |
| `token` | `internal/token/` |
| `http` | `internal/http/` |
| `service entry point` | `cmd/token-gate/` |
| `build` | `go.mod`, `go.sum`, `.golangci.yml`, `.github/workflows/ci.yml` |

`docs/adr/` and `AGENTS.md` belong to no layer. When you add a file outside these paths, extend the layer map or the list of paths that belong to no layer.

## Records that govern a change

`Accepted` records govern changes. `Proposed`, `Rejected`, and `Superseded` records are nonbinding.

Before changing governed code, read **Terms**, **Rules**, **Confirmation**, and **Implementation notes** in the records that apply. You can choose details that the rules leave open.

## Commit and pull request trailers

End each commit message and pull request description for a governed code change with `Implements:` and `Defers:`. Each commit lists its own rules. The pull request description covers the full change.

- Use `Implements:` for rules the change satisfies in every case.
- Use `Defers:` for rules the change leaves wholly or partly unmet. Give an existing issue or pull request for each rule. If a rule has no target, ask for an issue and identify the rule in the pull request description. Add the trailer entry once the target exists.

Use the following format. Leave a trailer's value empty when it has no entries.

```text
Implements: ADR-NNNN Rn
Defers: ADR-NNNN Rn to #<issue-or-pr-number>
```

## Review

Use **Checking a change** in the ADR authoring skill. `<pinned link to Checking a change>`
````

### File: AGENTS.md

````markdown
# Agent instructions

- Run `go test ./...` and `golangci-lint run` before you commit.
- Write commit messages in Conventional Commits.

The ADRs govern code under the paths mapped in the [ADR reading guide](docs/adr/README.md). Read the guide before changing that code. End each commit message and pull request description for the change with the `Implements:` and `Defers:` trailers.
````

### Message to the user

ADR-0012 records both import restrictions and identifies `token-no-http` as the existing CI check. The reading guide uses empty trailer values when a governed code change has no rules to list.

What date was ADR-0012 accepted? Which pinned GitHub URL should the guide use for **Checking a change** in the ADR authoring skill?

## Request 2

### File: docs/adr/0013-reject-tokens-with-algorithm-none.md

````markdown
# Reject tokens whose header names algorithm `none`

## Status

Accepted

<!-- markdownlint-disable MD001 -->
#### Date

`<acceptance date>`

#### Owner

@example-security-architect

#### Participants and approvers

Security architect @example-security-architect approves R1.
<!-- markdownlint-enable MD001 -->

## Context

The service checks each request's token before policy evaluation. The algorithm `none` designates an unsigned token.

## Decision

We will reject tokens whose header names algorithm `none`.

### Terms

- **Token whose header names `none`** means a token whose header algorithm field has the exact string value `none`.

### Rules

#### Token rejection

- **R1** (`token`, `http`). When a request presents a token whose header names `none`, the verifier in `internal/token/verify` rejects the token with reason code `TOKEN_ALG_NONE`. The HTTP server responds to that request with HTTP 401 and the same reason code.

### Justification

A token that names `none` provides no signature to verify. The reason code lets clients distinguish this rejection from other HTTP 401 responses (R1).

### Alternatives considered

- **A1. Let tokens that name `none` pass verification.** R1 excludes this option because it would admit tokens without a verified signature to policy evaluation.

## Consequences

### Negative

- Tests that use `none` tokens to reach policy evaluation through the HTTP server need tokens that pass verification (R1).
````

### Message to the user

ADR-0013 records the verifier's rejection and the HTTP response. R1 has no automated coverage yet. A request-level regression test can confirm both HTTP 401 and `TOKEN_ALG_NONE`.

What date was ADR-0013 accepted?
