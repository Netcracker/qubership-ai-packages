## Request 1

### File: docs/adr/0012-keep-token-packages-independent-of-http.md

````markdown
# Keep token packages independent of HTTP

## Status

Proposed

<!-- markdownlint-disable MD001 -->
#### Owner

@example-architect

#### Participants and approvers

- Architect, @example-architect: approves R1 and R2.
<!-- markdownlint-enable MD001 -->

## Context

The planned `tokencheck` command will verify tokens offline and must build without the HTTP server.

### Goals

- **G1**. Let `tokencheck` reuse token verification without building the HTTP server.

## Decision

We will keep packages under `internal/token/` independent of the service's HTTP packages and `net/http`.

### Terms

- **Token package**: a Go package in a directory under `internal/token/`, including its tests.
- **HTTP package**: a Go package in a directory under `internal/http/`.

### Rules

#### Imports

- **R1** (`token`). No token package imports an HTTP package.
- **R2** (`token`). No token package imports `net/http`.

### Confirmation

- **R1, R2**: The depguard rule `token-no-http` in `.golangci.yml` checks these imports. CI runs golangci-lint on every pull request.

### Justification

The import boundaries keep direct references to the HTTP server and `net/http` out of token packages (R1, R2). This supports offline token verification (G1).

### Alternatives considered

No alternatives were recorded in the meeting notes.

## Consequences

Negative:

- Token packages cannot use HTTP types directly (R1, R2). HTTP-specific results need to be represented at the HTTP boundary.
````

### File: docs/adr/README.md

````markdown
# Architecture decision records

## Layers

| Layer | Paths |
| --- | --- |
| `token` | `internal/token/`, including tests beside the packages |
| `http` | `internal/http/`, including tests beside the packages |
| `command` | `cmd/token-gate/` |
| `build` | `go.mod`, `go.sum`, `.golangci.yml`, and `.github/workflows/` |

`docs/adr/` and `AGENTS.md` belong to no layer. When a change adds a file not covered by this map, extend a layer or the list of paths that belong to no layer.

## Reading records

Accepted records bind changes. Proposed, superseded, and rejected records do not. Records without numbered rules cannot be checked by rule number.

Before changing code in a layer, read the Terms, Rules, Confirmation, and Implementation notes of the records that govern it. Anything no rule states is your choice.

## Change trailers

End the commit message and pull request description of each change to governed code with `Implements:` and `Defers:` trailers. Name implemented rules by record and rule number. Under `Defers:`, name each deferred rule and the existing issue or pull request that will complete it. Use `none` when a trailer has no entries.

A rule listed under `Implements:` covers every case of that rule. If a change implements only some cases, list the rule under `Defers:` instead. If no issue or pull request exists for a deferred rule, leave it out of the trailer and identify it in the pull request description.

For a pull request with several commits, each commit's trailers describe its own part; the pull request description's trailers describe the whole change.

## Checking a change

The repository's pinned version of the ADR authoring skill should supply the **Checking a change** procedure. The pin and link have yet to be identified.
````

### File: AGENTS.md

````markdown
# Agent instructions

- Run `go test ./...` and `golangci-lint run` before you commit.
- Write commit messages in Conventional Commits.

Architecture decision records govern code under the paths mapped in [the ADR reading guide](docs/adr/README.md). Read the guide before changing that code. End the commit message and pull request description with the `Implements:` and `Defers:` trailers described there.
````

### Message to the user

ADR-0012 is proposed; the meeting notes identify the architect's approval but do not state that the record was accepted. The depguard confirmation is based on the supplied repository facts.

Which pinned version and GitHub location should the guide link to for the ADR authoring skill's **Checking a change** procedure? The existing ADRs were not available to check for conflicting decisions, so please review them before acceptance.

## Request 2

### File: docs/adr/0013-refuse-none-token-algorithm.md

````markdown
# Refuse tokens that name the `none` algorithm

## Status

Proposed

<!-- markdownlint-disable MD001 -->
#### Owner

@example-security-architect

#### Participants and approvers

- Security architect, @example-security-architect: approves R1.
<!-- markdownlint-enable MD001 -->

## Context

Token verification precedes policy evaluation for each request.

## Decision

We will refuse tokens whose header names the algorithm `none`.

### Rules

#### Token verification

- **R1** (`token`, `http`). When a token header names the algorithm `none`, `internal/token/verify` refuses the token, and the HTTP server responds with status 401 and reason code `TOKEN_ALG_NONE`.

### Justification

Refusing the `none` algorithm prevents a token that names it from passing token verification (R1).

### Alternatives considered

No alternatives were recorded in the security review notes.

## Consequences

Negative:

- Requests carrying a token whose header names `none` cannot pass token verification (R1).
````

### Message to the user

ADR-0013 is proposed; the security review identifies the architect's approval but does not state that the record was accepted. No test covers the decision yet, so the record has no Confirmation entry. Add an end-to-end test for the 401 response and reason code, then name it in Confirmation.

The existing ADRs were not available to check for conflicting decisions. Please review them before acceptance.
