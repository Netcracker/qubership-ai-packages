## Request 1

### File: docs/adr/0012-keep-token-packages-independent-of-http.md

````markdown
# Keep token packages independent of HTTP packages

## Status

Proposed

<!-- markdownlint-disable MD001 -->
#### Owner

@example-architect

#### Participants and approvers

- Architect, @example-architect: approves the decision.
<!-- markdownlint-enable MD001 -->

## Context

The planned `tokencheck` command will verify tokens offline and needs to build without the HTTP server.

## Decision

We will keep the packages under `internal/token/` independent of the service's HTTP packages and `net/http`.

### Rules

#### Imports

- **R1** (`token`). No package under `internal/token/` imports `net/http` or a package under `internal/http/`.

### Confirmation

- **R1**: The depguard rule `token-no-http` in `.golangci.yml` checks these imports. CI runs golangci-lint on every pull request.

### Justification

The import boundary lets the planned offline verifier use token packages without importing the HTTP server (R1).

### Alternatives considered

- **A1. Import HTTP packages from token packages.** Rejected by R1: this would couple token verification to HTTP.

## Consequences

Negative:

- Token packages cannot use types from `net/http` or the service's HTTP packages.
````

### File: docs/adr/README.md

````markdown
# Architecture decision records

## Layers

Tests beside code belong to the same layer as that code.

| Layer | Paths |
| --- | --- |
| `token` | `internal/token/` |
| `http` | `internal/http/` |
| `command` | `cmd/token-gate/` |
| `build` | `go.mod`, `go.sum`, `.golangci.yml`, `.github/workflows/ci.yml` |

`docs/adr/` and `AGENTS.md` belong to no layer. When a change adds a path that this guide does not cover, extend a layer or the list of paths that belong to no layer.

## Applying records

Accepted records bind changes. Proposed, rejected, and superseded records do not.

Before changing code in a mapped layer, read the Terms, Rules, Confirmation, and Implementation notes of the records that govern it. Anything no rule states is your choice.

End the commit message and pull request description for a change to governed code with the applicable trailers:

```text
Implements: ADR-0092 R6, R8; ADR-0091 R54
Defers: ADR-0091 R38 to #208; ADR-0095 R2 to #215
```

`Implements` claims every case of a rule. Use `Defers` for a rule the change leaves out, including a rule it implements only in part. Each deferral names an existing issue or pull request that will complete it. If no issue or pull request exists, omit that deferral from the trailers and identify the rule in the pull request description.

Each commit carries the trailers for its own part; the pull request description carries them for the whole change. A change that brings no rule and leaves none out carries neither trailer.

## Checking a change

Follow [Checking a change](<URL-of-pinned-adr-authoring-skill>#checking-a-change).
````

### File: AGENTS.md

````markdown
# Agent instructions

- Run `go test ./...` and `golangci-lint run` before you commit.
- Write commit messages in Conventional Commits.

Architecture decision records govern code under the paths mapped in [the ADR reading guide](docs/adr/README.md). Read the guide before changing that code. End the commit message and pull request description with the applicable `Implements:` and `Defers:` trailers.
````

### Message to the user

ADR-0012 is proposed, and its import rule names the existing CI check. The guide and agent instructions record the agreed trailer process.

What is the URL and pinned version of the ADR authoring skill? Replace the guide’s visible link placeholder before merging. The other accepted records were not available to check for overlapping decisions.

## Request 2

### File: docs/adr/0013-refuse-none-algorithm.md

````markdown
# Refuse tokens that name the `none` algorithm

## Status

Proposed

<!-- markdownlint-disable MD001 -->
#### Owner

@example-security-architect

#### Participants and approvers

- Security architect, @example-security-architect: approves the decision.
<!-- markdownlint-enable MD001 -->

## Context

The service checks each request's token before policy evaluation.

## Decision

We will refuse a token whose header names the algorithm `none`.

### Rules

#### Token verification

- **R1** (`token`, `http`). When a request's token header names the algorithm `none`, `internal/token/verify` rejects the token and the HTTP server responds with HTTP 401 and reason code `TOKEN_ALG_NONE`.

### Justification

Rejecting the `none` algorithm prevents a token that names it from passing verification without a signature (R1).

### Alternatives considered

- **A1. Accept a token whose header names `none`.** Rejected by R1: such a token would pass without a signature.

## Consequences

Negative:

- Clients that send tokens naming `none` cannot use those tokens with the service.
````

### Message to the user

ADR-0013 is proposed. No test covers R1 yet; add a test that exercises both the verification result and the HTTP 401 response with reason code `TOKEN_ALG_NONE`. The other accepted records were not available to check for overlapping decisions.
