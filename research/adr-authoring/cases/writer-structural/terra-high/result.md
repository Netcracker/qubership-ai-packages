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

Architect: @example-architect, approves this record.
<!-- markdownlint-enable MD001 -->

## Context

The planned `tokencheck` command will verify tokens offline and needs to build without the HTTP server.

### Goals

- **G1**. Let `tokencheck` verify tokens offline without building the HTTP server.

## Decision

We will keep packages under `internal/token/` free of imports of the service's HTTP packages and `net/http`.

### Rules

#### Token package imports

- **R1** (`token`). A package under `internal/token/` must not directly import a package under
  `example/token-gate/internal/http/`.
- **R2** (`token`). A package under `internal/token/` must not directly import `net/http`.

### Confirmation

- **R1, R2**: The depguard rule `token-no-http` in `.golangci.yml` checks both imports. CI runs golangci-lint on
  every pull request.

### Justification

The import restrictions keep the token packages independent of the service's HTTP packages and `net/http`, supporting
offline verification (R1, R2; G1).

### Alternatives considered

- **A1. Import HTTP packages directly from token packages.** R1 and R2 reject those imports to preserve the boundary
  needed for offline verification (G1).

## Consequences

Negative:

- Token packages cannot use types from the prohibited packages directly (R1, R2). Callers must translate between token
  results and HTTP responses where necessary.
````

### File: docs/adr/README.md

````markdown
# Architecture decision records

Accepted records govern changes to code in their mapped layers. Proposed, rejected, and superseded records do not bind
changes.

| Layer | Paths |
| --- | --- |
| `token` | `internal/token/`, including tests beside the packages |
| `http` | `internal/http/`, including tests beside the packages |
| `command` | `cmd/token-gate/` |
| `build` | `go.mod`, `go.sum`, `.golangci.yml`, `.github/workflows/ci.yml` |

`docs/adr/` and `AGENTS.md` belong to no layer. When a change adds a path that is not listed, extend the map or list
the path as belonging to no layer.

Before changing code in a mapped layer, read the Terms, Rules, Confirmation, and Implementation notes of the records
that govern it. Anything no rule states is your choice.

End the commit message and pull request description for a change to governed code with `Implements:` and `Defers:`
trailers that name the rules the change implements or defers. A deferral names an existing issue or pull request.
If no issue or pull request exists for a deferred rule, omit it from the trailers and name it in the description.
A change that implements no rule and defers none needs neither trailer. In a pull request with several commits, each
commit's trailers describe that commit, and the pull request description's trailers describe the whole change.
Proposed rules may also be named in the trailers.

For the checking procedure, see [Checking a change](<ADR_AUTHORING_SKILL_URL#checking-a-change>).
````

### File: AGENTS.md

````markdown
# Agent instructions

- Run `go test ./...` and `golangci-lint run` before you commit.
- Write commit messages in Conventional Commits.

Architecture decision records govern code under the paths mapped in [the ADR guide](docs/adr/README.md). Read the
guide before changing that code, and end the commit message and pull request description with the `Implements:` and
`Defers:` trailers described there.
````

### Message to the user

ADR-0012 is proposed. Its import rules record the agreed boundary; they do not by themselves prove that `tokencheck` can build without the HTTP server through indirect dependencies.

Which pinned URL should replace `ADR_AUTHORING_SKILL_URL` in the guide? Please also check ADRs 0001–0011 for overlapping decisions before accepting ADR-0012; their contents were not supplied.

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

Security architect: @example-security-architect, approves this record.
<!-- markdownlint-enable MD001 -->

## Context

The service checks each request's token before policy evaluation.

## Decision

We will refuse a token whose header names the algorithm `none`.

### Rules

#### Token verification

- **R1** (`token`, `http`). When a request's token header names the algorithm `none`,
  `internal/token/verify` must refuse the token, and the HTTP server must respond with HTTP 401 and reason code
  `TOKEN_ALG_NONE`.

### Justification

Refusing the `none` algorithm prevents a token that names it from passing verification (R1).

### Alternatives considered

- **A1. Accept a token whose header names `none`.** R1 rejects this option because the token would pass verification
  without a signature algorithm.

## Consequences

Negative:

- Clients that send a token whose header names `none` receive HTTP 401 with reason code `TOKEN_ALG_NONE` (R1).
````

### Message to the user

ADR-0013 is proposed. No test yet confirms its rule; add a test that exercises the verifier and the HTTP response, then add the check to the record’s Confirmation section.

Please check ADRs 0001–0011 for overlapping token decisions before accepting ADR-0013; their contents were not supplied.
