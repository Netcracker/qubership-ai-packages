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

Architect: @example-architect, approver

#### Related ADRs

None
<!-- markdownlint-enable MD001 -->

## Context

The planned `tokencheck` command will verify tokens offline and needs to build without the HTTP server.

### Goals

- **G1**. Allow offline token verification without building the HTTP server.

## Decision

We will keep the token packages free of imports from the service's HTTP packages and from `net/http`.

### Terms

- **Token package**: a Go package in `internal/token/` or a directory beneath it.
- **HTTP package**: a Go package in `internal/http/` or a directory beneath it.

### Rules

#### Imports

- **R1** (`token`). A token package does not directly import an HTTP package.
- **R2** (`token`). A token package does not directly import `net/http`.

### Confirmation

- **R1**: the `token-no-http` depguard rule in `.golangci.yml`, run by CI.
- **R2**: the `token-no-http` depguard rule in `.golangci.yml`, run by CI.

### Implementation notes

Adds no requirement. Token packages can return domain results that the HTTP layer maps to HTTP responses.

### Justification

The import boundary lets the planned offline command reuse token verification without directly depending on the HTTP
packages (R1, R2; G1).
````

### File: docs/adr/README.md

````markdown
# Architecture decision records

## Layers

| Layer | Paths |
| --- | --- |
| `token` | `internal/token/`, including tests beside the code |
| `http` | `internal/http/`, including tests beside the code |
| `command` | `cmd/token-gate/` |
| `build` | `go.mod`, `go.sum`, `.golangci.yml`, and `.github/workflows/` |

`docs/adr/` and `AGENTS.md` belong to no layer. When a change adds a path that this map does not cover, extend the map
or the list of paths that belong to no layer.

## Reading records

Rules in `Accepted` records bind changes. Rules in `Proposed`, `Rejected`, and `Superseded` records do not bind.
A rule that its own record names as replaced under **Related ADRs** does not apply; the replacing rule governs instead.

Before changing code in a mapped layer, read **Related ADRs**, **Terms**, **Rules**, **Confirmation**, and
**Implementation notes** in the records that govern it. Anything no rule states is your choice.

## Citations

In code comments, documentation, and change descriptions, cite a numbered element with its full address, such as
`ADR-0012 R1`. Give each element its own address, as in `ADR-0012 R1` and `ADR-0012 R2`; do not use ranges. Keep each
address on one line.

## Change trailers

End the commit message and pull request description for a change to governed code with the applicable `Implements:`
and `Defers:` trailers. For example, with existing issue 208:

```text
Implements: ADR-0012 R1
Defers: ADR-0012 R2 to #208
```

`Implements` claims every case of a rule. If a change implements only some cases, name the rule under `Defers` with the
existing issue or pull request that will bring the rest. Every `Defers` target must exist; do not use a placeholder.
If no target exists, ask for an issue to be opened. Until one exists, leave the rule out of the trailers and describe
the gap in the pull request description.

In a pull request with several commits, each commit carries trailers for its own part, and the pull request description
carries trailers for the whole change. A change that brings no rule and leaves none out carries neither trailer.
Trailers may also name rules in a `Proposed` record.
````

### File: AGENTS.md

````markdown
# Agent instructions

- Run `go test ./...` and `golangci-lint run` before you commit.
- Write commit messages in Conventional Commits.

The architecture decision records govern code under the paths mapped in [the ADR reading guide](docs/adr/README.md).
Read the guide before changing that code. End the commit message and pull request description with the applicable
trailers described there.
````

### Message to the user

ADR-0012 is proposed. The supplied facts do not establish an acceptance date or confirm that the team accepted the record.

The guide needs a link to the ADR authoring skill’s “Checking a change” section. Which version-pinned GitHub URL should it use? The repository does not use APM, and no pinned URL was supplied.

The other accepted records were not available to search for overlapping decisions. Were any alternatives to the import boundary considered?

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

Security architect: @example-security-architect, approver

#### Related ADRs

None
<!-- markdownlint-enable MD001 -->

## Context

The service checks each request's token before policy evaluation.

## Decision

We will refuse tokens whose headers name the algorithm `none`.

### Rules

#### Token verification

- **R1** (`token`, `http`). When a request's token header names the algorithm `none`, token verification refuses the
  token and the HTTP server responds with status 401 and reason code `TOKEN_ALG_NONE`.

### Implementation notes

Adds no requirement. The algorithm check belongs in `internal/token/verify`; the HTTP layer can map the verification
result to the response required by R1.
````

### Message to the user

ADR-0013 is proposed. The supplied facts do not establish an acceptance date or confirm that the team accepted the record.

No test covers ADR-0013 R1 yet. Add a test covering the verification result and the HTTP response, then add the check to the record’s **Confirmation** section.

The other accepted records were not available to search for overlapping decisions. Were any alternatives to refusing `none` considered?
