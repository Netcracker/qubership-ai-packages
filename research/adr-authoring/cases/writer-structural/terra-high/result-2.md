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
<!-- markdownlint-enable MD001 -->

## Context

The planned `tokencheck` command will verify tokens offline and needs to build without the HTTP server.

### Goals

- **G1**. Allow offline token verification without building the HTTP server.

## Decision

We will keep the token packages independent of the service's HTTP packages and `net/http`.

### Terms

- **Token package**: a Go package in `internal/token/` or a directory beneath it.
- **HTTP package**: a Go package in `internal/http/` or a directory beneath it.

### Rules

#### Imports

- **R1** (`token`). No token package directly imports an HTTP package.
- **R2** (`token`). No token package directly imports `net/http`.

### Confirmation

- **R1**: the `token-no-http` depguard rule in `.golangci.yml`, run by golangci-lint in CI.
- **R2**: the `token-no-http` depguard rule in `.golangci.yml`, run by golangci-lint in CI.

### Justification

The import restrictions keep direct dependencies on the HTTP server and HTTP types out of the token packages (R1, R2).
This supports offline verification (G1).
````

### File: docs/adr/README.md

````markdown
# Reading the architecture decision records

## Layers

| Layer | Paths |
| --- | --- |
| `token` | `internal/token/`, including tests beside the code |
| `http` | `internal/http/`, including tests beside the code |
| `command` | `cmd/token-gate/`, including tests beside the code |
| `build` | `go.mod`, `go.sum`, `.golangci.yml`, and `.github/workflows/ci.yml` |

`docs/adr/` and `AGENTS.md` belong to no layer. When a change adds a path that this map does not cover, extend the map
or the list of paths that belong to no layer. A path constrained by a rule belongs to a layer.

## Binding records

Rules in `Accepted` records bind changes. Rules in `Proposed`, `Rejected`, and `Superseded` records do not bind.
A rule whose own record names it as replaced under **Related ADRs** does not apply; the replacing rule governs instead.

Before changing code, read **Related ADRs**, **Terms**, **Rules**, **Confirmation**, and **Implementation notes** in
the records that govern the affected code. Anything no rule states is your choice.

## Citations

In code comments, documentation, and descriptions, cite each numbered element with its full address, such as
`ADR-0012 R1`. For several elements, give each its own address, such as `ADR-0012 R1` and `ADR-0012 R2`. Do not use
a range. Keep each address on one line.

## Change trailers

End each commit message and pull request description for a change to governed code with `Implements:` and `Defers:`
trailers. For example:

```text
Implements: ADR-0012 R1; ADR-0012 R2
Defers: ADR-0091 R38 to #208
```

`Implements` claims every case of each named rule. If a change brings only some cases of a rule, name the rule under
`Defers` with the existing issue or pull request that will bring the rest. A deferral target must exist.

If no issue or pull request exists for a deferred rule, ask for an issue to be opened. Leave that rule out of the
trailers and identify it in the pull request description as waiting for a change without an issue.

A trailer may name a rule of a `Proposed` record. In a pull request with several commits, each commit names the rules
for its own part, and the pull request description names the rules for the whole change.

Use `None` for a trailer with no entries. A change that brings no rule and leaves none out, such as a refactoring that
keeps every rule met, uses `None` for both trailers.
````

### File: AGENTS.md

````markdown
# Agent instructions

- Run `go test ./...` and `golangci-lint run` before you commit.
- Write commit messages in Conventional Commits.

The architecture decision records govern code under the paths mapped in
[the ADR reading guide](docs/adr/README.md). Read the guide before changing that code. End each commit message and pull
request description for a change to governed code with the `Implements:` and `Defers:` trailers described in the guide.
````

### Message to the user

ADR-0012 is proposed; the meeting notes identify an approver but do not state that the record was accepted. What date was the decision accepted?

Were any alternatives considered for the import restrictions?

The guide needs a link to the ADR authoring skill’s “Checking a change” section. Which GitHub location and pinned version does the repository use for that skill?

## Request 2

### File: docs/adr/0013-refuse-tokens-with-algorithm-none.md

````markdown
# Refuse tokens that name the `none` algorithm

## Status

Proposed

<!-- markdownlint-disable MD001 -->
#### Owner

@example-security-architect

#### Participants and approvers

Security architect: @example-security-architect, approver
<!-- markdownlint-enable MD001 -->

## Context

The service checks each request's token before policy evaluation.

## Decision

We will refuse a request whose token header names the `none` algorithm.

### Rules

#### Token verification

- **R1** (`token`, `http`). When a request's token header names the algorithm `none`, the service refuses the request
  with HTTP 401 and the reason code `TOKEN_ALG_NONE`.

### Implementation notes

Adds no requirement. The algorithm check sits in `internal/token/verify`; the HTTP layer can map its result to the
response required by R1.
````

### Message to the user

ADR-0013 is proposed; the review notes identify an approver but do not state that the record was accepted. What date was the decision accepted?

No test covers ADR-0013 R1 yet. Add an end-to-end test for the HTTP status and reason code, and add the test to the record’s Confirmation section once it exists.

Is `TOKEN_ALG_NONE` a machine-readable reason code that callers match? Were any alternatives considered for this decision?
