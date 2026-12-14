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

- Architect, @example-architect: approves this decision.
<!-- markdownlint-enable MD001 -->

## Context

The service verifies tokens before policy evaluation. The planned `tokencheck` command will verify tokens offline and
needs to build without the HTTP server.

## Decision

We will keep packages under `internal/token/` independent of the service's HTTP packages and `net/http`.

### Rules

#### Token package imports

- **R1** (`token`). Packages under `internal/token/` do not import packages under `internal/http/`.
- **R2** (`token`). Packages under `internal/token/` do not import `net/http`.

### Confirmation

- **R1, R2**: the depguard rule `token-no-http` in `.golangci.yml` checks these imports. CI runs golangci-lint on
  every pull request.

### Justification

Keeping HTTP imports out of token packages lets the planned offline command use token verification without depending
directly on the HTTP server or `net/http` (R1, R2).

### Alternatives considered

- **A1. Import HTTP packages from token packages.** Rejected by R1 and R2: those imports couple token code to HTTP.

## Consequences

Negative:

- Token packages need HTTP-independent representations for results that the HTTP server maps to responses.
````

### File: docs/adr/README.md

````markdown
# Reading the architecture decision records

Read the records that govern a change before changing code in their layers.

## Layers

| Layer | Paths |
| --- | --- |
| `token` | `internal/token/`, including tests beside the packages |
| `http` | `internal/http/`, including tests beside the code |
| `command` | `cmd/token-gate/` |
| `build` | `go.mod`, `go.sum`, `.golangci.yml`, `.github/workflows/ci.yml` |

`docs/adr/` and `AGENTS.md` belong to no layer. When a change adds a path that this guide does not cover, extend the
map or the list of paths that belong to no layer.

## Binding records

Accepted records bind changes. Proposed, superseded, and rejected records do not. Accepted records without numbered
rules are reported as unchecked when a change is checked.

For each governing record, read **Terms**, **Rules**, **Confirmation**, and **Implementation notes** where present.
Anything no rule states is the implementer's choice.

## Change trailers

End the commit message for each change to governed code and the pull request description with these trailers:

```text
Implements: ADR-0092 R6, R8; ADR-0091 R54
Defers: ADR-0091 R38 to #208; ADR-0095 R2 to #215
```

`Implements` claims every case of a rule. Use `Defers` for a rule whose remaining cases an existing issue or pull
request will bring. If no issue or pull request exists, leave the rule out of the trailers and say in the description
that it awaits a change with no issue yet. A change that brings no rule and leaves none out carries neither trailer.
The pull request description covers the whole change; each commit covers its own part.

For the checking procedure, see [Checking a change](<PINNED_SKILL_URL>#checking-a-change).
````

### File: AGENTS.md

````markdown
# Agent instructions

- Run `go test ./...` and `golangci-lint run` before you commit.
- Write commit messages in Conventional Commits.

Architecture decision records govern code under the paths mapped in [the ADR reading guide](docs/adr/README.md). Read
the guide before changing that code. End the commit message and pull request description with the `Implements:` and
`Defers:` trailers as the guide describes.
````

### Message to the user

ADR-0012 records the import boundary and names the existing depguard check. It is proposed; no acceptance date was supplied.

What is the pinned GitHub URL for the ADR authoring skill? Replace `<PINNED_SKILL_URL>` in the guide before merging. The other existing records were not supplied, so their decisions need a check for overlap or conflicts with ADR-0012.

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

- Security architect, @example-security-architect: approves this decision.
<!-- markdownlint-enable MD001 -->

## Context

The service checks a request's token before policy evaluation. The algorithm check sits in `internal/token/verify`.

## Decision

We will refuse a token whose header names the algorithm `none`.

### Rules

#### Algorithm refusal

- **R1** (`token`, `http`). When a request's token header names the algorithm `none`, token verification refuses the
  token, and the HTTP server responds with status 401 and reason code `TOKEN_ALG_NONE`.

### Justification

Refusing the `none` algorithm prevents a token that names it from passing verification (R1).

### Alternatives considered

- **A1. Accept a token whose header names the algorithm `none`.** Rejected by R1: the token would pass this algorithm
  check.

## Consequences

Negative:

- Clients that send tokens naming `none` must use another token algorithm.
````

### Message to the user

ADR-0013 records the refusal and the HTTP response as one rule spanning token verification and the HTTP server. It is proposed; no acceptance date was supplied. No test covers the rule yet, so the record has no confirmation entry.

The existing records were not supplied, so their decisions need a check for overlap or conflicts with ADR-0013.
