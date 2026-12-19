## Request 1

### File: docs/adr/0012-keep-token-packages-independent-of-http.md

````markdown
# Keep token packages independent of HTTP

## Status

Accepted

<!-- markdownlint-disable MD001 -->
#### Owner

@example-architect

#### Participants and approvers

Architect @example-architect approves R1.
<!-- markdownlint-enable MD001 -->

## Context

The service parses and verifies tokens in `internal/token/`. The planned `tokencheck` command will reuse token verification for offline checks.

### Goals

- **G1**. Build `tokencheck` without the service's HTTP server.

## Decision

We will keep direct imports of the service's HTTP packages and `net/http` out of token packages.

### Terms

- A **token package** has its source directory at `internal/token/` or in a subdirectory. Its colocated test files are in scope.
- A **service HTTP package** has the import path `example/token-gate/internal/http` or an import path beginning with `example/token-gate/internal/http/`.

### Rules

#### Token package imports

- **R1** (`token`). No token package may import a service HTTP package or the standard library package `net/http`.

### Confirmation

- **R1**. The depguard rule `token-no-http` in `.golangci.yml` flags both forbidden imports. The pull request workflow in `.github/workflows/ci.yml` runs golangci-lint and fails if the rule reports a violation.

### Justification

R1 keeps the token packages reusable by `tokencheck` without a direct dependency on the service's HTTP server or Go's `net/http` package (G1).

### Alternatives considered

- **A1. Pass an HTTP request directly to the token verifier.** Using `net/http.Request` in the verifier would add the dependency forbidden by R1 and tie the verifier's input to HTTP (G1).

## Consequences

### Negative

- HTTP callers may need an adapter to extract token data from a request before calling the verifier (R1).
````

### File: docs/adr/README.md

````markdown
# Architecture decision records

Read the records that govern your changes before editing code in a mapped layer. Use their **Terms**, **Rules**, **Confirmation**, and **Implementation notes**. Anything the rules leave open is your choice.

## Layers

| Layer | Role | Paths |
| --- | --- | --- |
| `token` | Token parsing and verification | `internal/token/` |
| `http` | HTTP server, middleware, and handlers | `internal/http/` |
| `service` | Service entry point | `cmd/token-gate/` |
| `build` | Go module dependencies, lint configuration, and CI | `go.mod`, `go.sum`, `.golangci.yml`, `.github/workflows/ci.yml` |

Tests beside the code belong to the same layer as the code they test. `docs/adr/` and `AGENTS.md` belong to no layer. When you add a path that this guide does not cover, extend the layer map or the list of paths outside the layers.

## Binding records

`Accepted` records bind changes. `Proposed`, `Superseded`, and `Rejected` records are nonbinding.

## Change trailers

End each commit message for governed code with `Implements:` and `Defers:` trailers for that commit. End the pull request description with trailers for the whole change.

```text
Implements: ADR-NNNN R1, R2
Defers: ADR-NNNN R3 to #<issue-or-pull-request-number>
```

Use `Implements:` for rules the change fulfills in every case. Use `Defers:` for rules the change leaves wholly or partly unmet, and name the existing issue or pull request that will complete each rule. If a deferred rule has no tracking issue or pull request, name the rule in the pull request description outside the trailers. A change that implements and defers no rules carries neither trailer.

## Checking changes

Use the **Checking a change** section of the `adr-authoring` skill when reviewing a change.
````

### File: AGENTS.md

````markdown
# Agent instructions

- Run `go test ./...` and `golangci-lint run` before you commit.
- Write commit messages in Conventional Commits.

Architecture decision records govern code under the paths mapped in the [ADR reading guide](docs/adr/README.md). Read the guide before changing that code. End the commit message and pull request description with the `Implements:` and `Defers:` trailers as specified in the guide.
````

### Message to the user

ADR-0012 records the token package import boundary and identifies `token-no-http` as the existing pull request check. The reading guide maps the repository layers and documents the agreed trailers.

What date did @example-architect approve the decision? Which pinned GitHub URL should the guide link to for the `adr-authoring` skill’s **Checking a change** section?

## Request 2

### File: docs/adr/0013-reject-tokens-with-algorithm-none.md

````markdown
# Reject tokens that declare the `none` algorithm

## Status

Accepted

<!-- markdownlint-disable MD001 -->
#### Owner

@example-security-architect

#### Participants and approvers

Security architect @example-security-architect approves R1.
<!-- markdownlint-enable MD001 -->

## Context

The service checks each request's token before policy evaluation. The `none` algorithm provides no cryptographic signature for the verifier to check.

## Decision

We will reject tokens that declare the `none` algorithm and give HTTP callers a specific reason code for the rejection.

### Rules

#### Token rejection

- **R1** (`token`, `http`). The token verifier rejects a token whose header declares `none` as its algorithm. For an HTTP request that presents that token for verification, the server returns HTTP 401 with reason code `TOKEN_ALG_NONE`.

### Implementation notes

Adds no requirement. Report the rejection from `internal/token/verify` as a verification result that the HTTP server can map to the response in R1.

### Justification

R1 prevents a token that declares an unsigned algorithm from reaching policy evaluation as a verified token. The reason code identifies the algorithm as the cause of the rejection (R1).

### Alternatives considered

- **A1. Treat `none` as a supported algorithm during verification.** The verifier could then accept a token whose claims have no cryptographic signature. R1 rules out that outcome.

## Consequences

### Negative

- A client that uses `none` tokens in smoke tests needs tokens that pass verification to exercise policy evaluation (R1).
````

### Message to the user

ADR-0013 records the verifier’s rejection and the HTTP 401 response with `TOKEN_ALG_NONE`. No test covers the rule yet. A regression test can send a request with a token that declares `none` and assert both the status and the reason code. Add the test to the record’s Confirmation section once it lands.

What date did @example-security-architect approve the decision?
