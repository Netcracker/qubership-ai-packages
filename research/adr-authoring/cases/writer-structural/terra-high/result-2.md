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

Approver: @example-architect
<!-- markdownlint-enable MD001 -->

## Context

The planned `tokencheck` command will verify tokens offline and needs to build without the HTTP server.

### Goals

- **G1**. Let `tokencheck` verify tokens offline without building the HTTP server.

## Decision

We will keep token packages independent of the service's HTTP packages and `net/http`.

### Terms

- **token package**: a Go package in `internal/token/` or a directory beneath it.
- **HTTP package**: a Go package in `internal/http/` or a directory beneath it.

### Rules

#### Imports

- **R1** (`token`). A token package does not import an HTTP package or `net/http`.

### Confirmation

- **R1**: the `token-no-http` depguard rule in `.golangci.yml` checks both import restrictions. CI runs
  golangci-lint on every pull request.

### Implementation notes

Adds no requirement. Token packages can return domain results that the HTTP layer maps to HTTP responses.

### Justification

The import boundary lets `tokencheck` use token verification without importing the HTTP server (R1, G1).
````

### File: docs/adr/README.md

````markdown
# Architecture decision records

## Layers

| Layer | Paths |
| --- | --- |
| `token` | `internal/token/`, including tests beside the code |
| `http` | `internal/http/`, including tests beside the code |
| `command` | `cmd/token-gate/`, including tests beside the code |
| `build` | `go.mod`, `go.sum`, `.golangci.yml`, `.github/workflows/` |

`docs/adr/` and `AGENTS.md` belong to no layer. When a change adds a path that this map does not cover, extend the
map or the list of paths that belong to no layer. A path belongs to no layer only while no rule constrains it.

## Applying records

Rules in `Accepted` records bind changes. `Proposed`, `Rejected`, and `Superseded` records do not bind changes.
A rule whose own record names it as replaced under **Related ADRs** does not apply; the replacing rule governs instead.

Before changing code, read **Related ADRs**, **Terms**, **Rules**, **Confirmation**, and **Implementation notes** in
the records that govern the affected code. Anything no rule states is the implementer's choice.

Use the whole address of a numbered element in code comments, documentation, and descriptions. For example, write
`ADR-0012 R1`. For several rules, give each its own address, such as `ADR-0012 R1; ADR-0013 R1`; do not use a range.
Keep each address on one line.

## Change trailers

A change to governed code ends its commit message and pull request description with `Implements:` and `Defers:`
trailers when it implements or defers rules. For example, using illustrative issue numbers:

```text
Implements: ADR-0012 R1; ADR-0013 R1
Defers: ADR-0014 R2 to #208
```

`Implements` claims every case of a rule. If a change brings only some cases, name the rule under `Defers` with the
existing issue or pull request that will bring the rest. A `Defers` target must exist. If no target exists, ask for
an issue to be opened, leave that rule out of the trailers, and say in the description which rule waits for a change
without an issue.

Each commit in a pull request carries the trailers for its own part; the pull request description carries them for
the whole change. Trailers may name rules in `Proposed` records. A change that brings no rule and leaves none out,
such as a refactoring or fix that keeps every rule met, carries neither trailer.
````

### File: AGENTS.md

````markdown
# Agent instructions

- Run `go test ./...` and `golangci-lint run` before you commit.
- Write commit messages in Conventional Commits.

The architecture records govern code under the paths mapped in [the ADR reading guide](docs/adr/README.md).
Read the guide before changing that code. End commit messages and pull request descriptions with the trailers
described in the guide when they apply.
````

### Message to the user

The record is `Proposed`: the architect approved the decision, but the acceptance date and explicit acceptance of the record were not supplied.

Which pinned version of the ADR authoring skill should the reading guide link to for the “Checking a change” procedure? The repository has no APM deployment or pinned skill URL in the supplied facts.

## Request 2

### File: docs/adr/0013-refuse-none-algorithm-tokens.md

````markdown
# Refuse tokens that name the `none` algorithm

## Status

Proposed

<!-- markdownlint-disable MD001 -->
#### Owner

@example-security-architect

#### Participants and approvers

Approver: @example-security-architect
<!-- markdownlint-enable MD001 -->

## Context

The service checks each request's token before policy evaluation.

## Decision

We will refuse tokens whose header names the `none` algorithm.

### Rules

#### Token verification

- **R1** (`token`, `http`). When a request's token header names the algorithm `none`, token verification in
  `internal/token/verify` refuses the token, and the HTTP server responds with status 401 and reason code
  `TOKEN_ALG_NONE`.
````

### Message to the user

The record is `Proposed`: the security architect approved the decision, but the acceptance date and explicit acceptance of the record were not supplied. No test covers ADR-0013 R1 yet, so the record has no Confirmation entry.
