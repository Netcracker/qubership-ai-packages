## Request 1

### File: docs/adr/0012-keep-token-imports-independent-of-http.md

````markdown
# Keep token imports independent of HTTP

## Status

Accepted

<!-- markdownlint-disable MD001 -->
#### Date

`<acceptance date>`

#### Owner

@example-architect

#### Participants and approvers

- Architect @example-architect approves R1 and R2.
<!-- markdownlint-enable MD001 -->

## Context

The service parses and verifies tokens in `internal/token/`. The planned `tokencheck` command will reuse token verification to check tokens offline.

## Decision

We will keep token packages independent of the service's HTTP packages and the Go `net/http` package through the import restrictions in R1 and R2.

### Terms

- A **token package** is a Go package in `internal/token/` or any of its subdirectories.
- A **service HTTP package** has the import path `example/token-gate/internal/http` or an import path that starts with `example/token-gate/internal/http/`.

### Rules

#### Token imports

- **R1** (`token`). Direct imports of service HTTP packages are forbidden in every token package.
- **R2** (`token`). Direct imports of `net/http` are forbidden in every token package.

### Confirmation

- **R1.** The `token-no-http` depguard rule in `.golangci.yml` fails on direct imports of service HTTP packages from token packages.
- **R2.** The same depguard rule fails on direct imports of `net/http` from token packages.

The pull request workflow in `.github/workflows/ci.yml` runs golangci-lint with this configuration.

### Justification

The planned `tokencheck` command needs to build without the service's HTTP server (R1). Keeping `net/http` out of token package imports keeps offline verification independent of the standard library's HTTP API (R2).

### Alternatives considered

- **A1. Reuse verification helpers from the HTTP server packages.** R1 rules out those imports because they would bring server packages into the offline build.
- **A2. Use `net/http` request types in token package APIs.** R2 rules out those imports because they would couple verification callers to HTTP request types.

## Consequences

**Negative**

- Sharing token logic implemented in a service HTTP package can require moving that logic to a package both the server and the offline verifier can import (R1).
````

### File: docs/adr/README.md

````markdown
# Reading architecture decision records

## Layers

| Layer | Role | Paths |
| --- | --- | --- |
| `token` | Token parsing and verification | `internal/token/` |
| `http` | HTTP server, middleware, and handlers | `internal/http/` |
| `entrypoint` | Service startup | `cmd/token-gate/` |
| `build` | Go module dependencies and pull request checks | `go.mod`, `go.sum`, `.golangci.yml`, `.github/workflows/ci.yml` |

Tests beside the code belong to the same layer. `AGENTS.md` and `docs/adr/` belong to no layer. When you add a file outside these paths, extend the map or list the path among those that belong to no layer.

## Records that govern a change

`Accepted` records bind changes. `Proposed`, `Rejected`, and `Superseded` records do not bind changes.

Before changing code under a mapped path, read **Terms**, **Rules**, **Confirmation**, and **Implementation notes** in the records that govern the change. You choose the implementation details the rules leave open.

## Change trailers

End each commit message and the pull request description with `Implements:` and `Defers:` when the change implements or defers rules. Each commit's trailers cover its own changes. The pull request description covers the whole change.

- Under `Implements:`, cite each rule the change implements in full, using `ADR-NNNN Rn`.
- Under `Defers:`, cite each rule the change leaves for later, including rules it implements only in part. Give the existing issue or pull request that will complete each rule.
- If a deferred rule has no issue or pull request, ask for an issue and name the rule. Until the issue exists, identify the rule in the pull request description and omit it from the trailers.
- Omit both trailers when the change implements and defers no rules.

## Change review

Use **Checking a change** in `adr-authoring` (`<version-pinned GitHub URL for the Checking a change section>`).
````

### File: AGENTS.md

````markdown
# Agent instructions

- Run `go test ./...` and `golangci-lint run` before you commit.
- Write commit messages in Conventional Commits.

Architecture decision records govern code under the paths mapped in the [ADR reading guide](docs/adr/README.md). Read the guide before changing that code. End each commit message and the pull request description with the `Implements:` and `Defers:` trailers as the guide specifies.
````

### Message to the user

ADR-0012 records the approved import boundary and points to the existing `token-no-http` check. The reading guide and `AGENTS.md` capture the agreed trailer convention.

What date did @example-architect approve the decision, and which version-pinned GitHub URL should the guide use for the `adr-authoring` **Checking a change** section?

## Request 2

### File: docs/adr/0013-reject-tokens-with-algorithm-none.md

````markdown
# Reject tokens that name the `none` algorithm

## Status

Accepted

<!-- markdownlint-disable MD001 -->
#### Date

`<acceptance date>`

#### Owner

@example-security-architect

#### Participants and approvers

- Security architect @example-security-architect approves R1.
<!-- markdownlint-enable MD001 -->

## Context

The service verifies request tokens before policy evaluation. The `none` algorithm indicates that the token has no signature to verify.

## Decision

We will reject `none` tokens during verification and give HTTP clients a specific reason for the rejection (R1).

### Terms

- A **`none` token** is a token whose header names `none` as its algorithm.

### Rules

#### Rejection during verification

- **R1** (`token`, `http`). The verifier in `internal/token/verify` rejects every `none` token. For an HTTP request that presents a `none` token for verification, the HTTP server returns status 401 and reason code `TOKEN_ALG_NONE`.

### Implementation notes

Adds no requirement. For R1, the verifier can return an error that identifies the rejection reason. The HTTP layer can map that error to the response.

### Justification

Rejecting a `none` token during verification keeps its unauthenticated claims out of policy evaluation. A specific reason code lets HTTP clients distinguish this rejection from other 401 responses (R1).

### Alternatives considered

- **A1. Accept `none` as a supported algorithm.** R1 rules out this option because it would let claims from an unsigned token reach policy evaluation.

## Consequences

**Negative**

- Clients that use `none` tokens as development fixtures need signed fixtures to exercise authenticated requests (R1).
````

### Message to the user

ADR-0013 records the verifier rejection and the HTTP response as one rule. No test covers ADR-0013 R1 yet. An HTTP regression test that exercises the verifier should assert both status 401 and `TOKEN_ALG_NONE`.

What date did @example-security-architect approve the decision?
