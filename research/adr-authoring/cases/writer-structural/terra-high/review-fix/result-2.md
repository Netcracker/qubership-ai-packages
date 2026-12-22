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

- Architect, @example-architect: approves R1 and R2.
<!-- markdownlint-enable MD001 -->

## Context

The service checks request tokens before policy evaluation. The planned `tokencheck` command will verify tokens offline and needs to build without the HTTP server.

### Goals

- **G1**. Let `tokencheck` use token verification without the HTTP server.

## Decision

We will keep packages under `internal/token/` free of imports of the service's HTTP packages and `net/http`.

### Rules

#### Token package imports

- **R1** (`token`). A package under `internal/token/` does not import a package under `internal/http/`.
- **R2** (`token`). A package under `internal/token/` does not import `net/http`.

### Confirmation

- **R1**: The `token-no-http` depguard rule in `.golangci.yml` checks imports of packages under `internal/http/`. CI runs golangci-lint on every pull request.
- **R2**: The `token-no-http` depguard rule in `.golangci.yml` checks imports of `net/http`. CI runs golangci-lint on every pull request.

### Justification

The import boundaries (R1, R2) support offline token verification without coupling token packages to the HTTP server (G1).

### Alternatives considered

No alternative was recorded in the meeting notes.

## Consequences

Negative:

- Token packages cannot use HTTP package types directly (R1, R2). An HTTP-facing caller must translate between its types and token package types, preserving the boundary for offline use (G1).
````

### File: docs/adr/README.md

````markdown
# Architecture decision records

Read the records that govern the code you change. Accepted records bind changes; Proposed, Rejected, and Superseded records do not.

## Layers

| Layer | Paths |
| --- | --- |
| `token` | `internal/token/`, including tests beside its packages |
| `http` | `internal/http/`, including tests beside its packages |
| `command` | `cmd/token-gate/` |
| `build` | `go.mod`, `go.sum`, `.golangci.yml`, `.github/workflows/ci.yml` |

`docs/adr/` and `AGENTS.md` belong to no layer. When a change adds a path that this map does not cover, extend a layer or list the path as belonging to no layer.

## Reading records

For each governing record, read **Terms**, **Rules**, **Confirmation**, and **Implementation notes** where present. Anything no rule states is the implementer's choice.

## Change trailers

A change to code under a mapped path ends its commit message and pull request description with `Implements:` and `Defers:` trailers when it brings or defers rules. Each commit describes its own part; the pull request description describes the whole change.

- `Implements:` names the rules the change brings in full.
- `Defers:` names each rule left unmet and an existing issue or pull request that will bring it.
- If no issue or pull request exists for a deferred rule, leave that rule out of the trailer and say in the pull request description that it has no issue yet.
- A change that brings no rule and leaves none out needs neither trailer.

For the review procedure, see [Checking a change](<URL-of-the-pinned-adr-authoring-skill>#checking-a-change).
````

### File: AGENTS.md

````markdown
# Agent instructions

- Run `go test ./...` and `golangci-lint run` before you commit.
- Write commit messages in Conventional Commits.

The architecture decision records govern code under the paths mapped in [the ADR reading guide](docs/adr/README.md). Read the guide before changing that code. End the commit message and pull request description with the `Implements:` and `Defers:` trailers as described in the guide.
````

### Message to the user

ADR-0012 is Proposed: the meeting notes record approval, but do not state that the record was accepted. The import checks are attributed to the existing depguard rule; the configuration could not be inspected.

What is the URL of the repository’s pinned version of the ADR authoring skill? Replace the placeholder in the reading guide with that URL before merging. The earlier records were not available to check for overlapping decisions.

## Request 2

### File: docs/adr/0013-refuse-tokens-with-algorithm-none.md

````markdown
# Refuse tokens whose algorithm is `none`

## Status

Proposed

<!-- markdownlint-disable MD001 -->
#### Owner

@example-security-architect

#### Participants and approvers

- Security architect, @example-security-architect: approves R1.
<!-- markdownlint-enable MD001 -->

## Context

The service checks each request's token before policy evaluation. The security review chose how to handle a token whose header names the algorithm `none`.

## Decision

We will refuse a request whose token header names the algorithm `none`.

### Rules

#### Refusal

- **R1** (`token`, `http`). When a request's token header names the algorithm `none`, verification in `internal/token/verify` refuses the token, and the HTTP server responds with status 401 and reason code `TOKEN_ALG_NONE`.

### Justification

Refusing the `none` algorithm (R1) prevents a token that names it from passing token verification.

### Alternatives considered

No alternative was recorded in the security review notes.

## Consequences

Negative:

- Requests using tokens whose header names `none` receive a refusal (R1), so their callers must use another algorithm.
````

### Message to the user

ADR-0013 is Proposed because the review notes do not state that the record was accepted. No test covers R1 yet, so the record names no confirmation check. The earlier records were not available to check for overlapping decisions.
