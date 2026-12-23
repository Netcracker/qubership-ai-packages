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

Architect: @example-architect, approves this record
<!-- markdownlint-enable MD001 -->

## Context

The service parses and verifies tokens before policy evaluation. The planned `tokencheck` command will verify tokens
offline and needs to build without the HTTP server.

### Goals

- **G1**. Let `tokencheck` reuse token verification without building the HTTP server.

## Decision

We will keep packages under `internal/token/` free of imports from `internal/http/` and of `net/http`.

### Rules

#### Token package imports

- **R1** (`token`). A package under `internal/token/` must not import a package under `internal/http/`.
- **R2** (`token`). A package under `internal/token/` must not import `net/http`.

### Confirmation

- **R1, R2**: the `token-no-http` depguard rule in [`.golangci.yml`](../../.golangci.yml) checks both restrictions.
  [CI](../../.github/workflows/ci.yml) runs golangci-lint on every pull request.

### Justification

The import restrictions keep token packages independent of the HTTP server and its standard-library interface (R1,
R2). This supports offline token verification (G1).

### Alternatives considered

- **A1. Import HTTP packages directly from token packages.** This would couple token packages to HTTP and is excluded
  by R1 and R2.

## Consequences

Negative:

- Token packages cannot use HTTP types directly (R1, R2). HTTP code must translate token results into HTTP responses,
  preserving the separation needed for offline use.
````

### File: docs/adr/README.md

````markdown
# Reading architecture decision records

Accepted records bind changes to the code they govern. Proposed, Rejected, and Superseded records do not bind changes.

## Layers

Tests beside code belong to the same layer as that code.

| Layer | Paths |
| --- | --- |
| `token` | `internal/token/` |
| `http` | `internal/http/` |
| `command` | `cmd/token-gate/` |
| `build` | `go.mod`, `go.sum`, `.golangci.yml`, `.github/workflows/ci.yml` |

`docs/adr/` and `AGENTS.md` belong to no layer. When a change adds a path that this guide does not cover, extend a
layer or the list of paths that belong to no layer.

## Working under a record

Before changing code in a mapped layer, read the Terms, Rules, Confirmation, and Implementation notes of the records
that govern it. Anything no rule states is your choice.

End each commit message and pull request description for a change to governed code with `Implements:` and `Defers:`
trailers naming the rules the change brings or leaves out. A deferral names an existing issue or pull request for the
remaining work. A change that brings no rule and leaves none out carries neither trailer. For a pull request with
several commits, each commit names its own rules and the description names the rules for the whole change.

If no issue or pull request exists for a deferred rule, omit that rule from the trailers and say in the description
that it awaits a change with no issue yet.

The repository has not pinned a version of the ADR authoring skill. Add a link to its **Checking a change** section
once a version is pinned.
````

### File: AGENTS.md

````markdown
# Agent instructions

- Run `go test ./...` and `golangci-lint run` before you commit.
- Write commit messages in Conventional Commits.

Architecture decision records govern code under the paths mapped in [the ADR reading guide](docs/adr/README.md).
Read the guide before changing that code. End the commit message and pull request description with the `Implements:`
and `Defers:` trailers as described in the guide.
````

### Message to the user

ADR-0012 is Proposed. The `token-no-http` rule checks the two import restrictions, but those restrictions alone do not establish that every dependency of the planned command is free of an HTTP server.

Which version and GitHub location of the ADR authoring skill should the reading guide link to for **Checking a change**? The supplied repository facts do not identify a pinned version. The contents of ADRs 0001–0010 were also unavailable, so their decisions could not be checked for overlap or conflict.

## Request 2

### File: docs/adr/0013-reject-tokens-with-algorithm-none.md

````markdown
# Reject tokens that name the `none` algorithm

## Status

Proposed

<!-- markdownlint-disable MD001 -->
#### Owner

@example-security-architect

#### Participants and approvers

Security architect: @example-security-architect, approves this record
<!-- markdownlint-enable MD001 -->

## Context

The service checks each request's token before policy evaluation. A token header can name `none` as its algorithm.

## Decision

We will reject a request whose token header names the algorithm `none`.

### Rules

#### Token verification

- **R1** (`token`, `http`). When a request's token header names the algorithm `none`, token verification in
  `internal/token/verify` rejects the token, and the HTTP server responds with status 401 and reason code
  `TOKEN_ALG_NONE`.

### Justification

Rejecting the `none` algorithm prevents a token using that algorithm from passing verification (R1).

### Alternatives considered

- **A1. Accept a token whose header names `none`.** R1 excludes this behavior because it would let the token pass the
  algorithm check without a signature algorithm.

## Consequences

Negative:

- Clients that send tokens naming `none` receive a rejection (R1). They must use a token that satisfies the service's
  verification requirements.
````

### Message to the user

ADR-0013 is Proposed. No test covers its rule yet; add a test that exercises both the verification result and the HTTP 401 response with reason code `TOKEN_ALG_NONE`.

The contents of ADRs 0001–0010 were unavailable, so their decisions could not be checked for overlap or conflict.
