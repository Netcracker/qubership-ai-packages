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

- **G1**. Let `tokencheck` reuse token verification without building the HTTP server.

## Decision

We will keep packages under `internal/token/` free of imports of HTTP packages.

### Rules

#### Imports

- **R1** (`token`). Packages under `internal/token/` must not directly import packages under
  `example/token-gate/internal/http/`.
- **R2** (`token`). Packages under `internal/token/` must not directly import `net/http`.

### Confirmation

- **R1**: the depguard rule `token-no-http` in `.golangci.yml`, run by CI on pull requests.
- **R2**: the depguard rule `token-no-http` in `.golangci.yml`, run by CI on pull requests.

### Justification

The import restrictions keep direct dependencies on the service's HTTP packages and Go's HTTP package out of token
packages (R1, R2), supporting G1.
````

### File: docs/adr/README.md

````markdown
# Architecture decision records

## Layers

Tests beside source files belong to the same layer as that source.

| Layer | Paths |
| --- | --- |
| `token` | `internal/token/` |
| `http` | `internal/http/` |
| `command` | `cmd/token-gate/` |
| `build` | `go.mod`, `go.sum`, `.golangci.yml`, `.github/workflows/` |

`docs/adr/` and `AGENTS.md` belong to no layer. When a change adds a file that this map does not cover, extend a layer
or the list of paths that belong to no layer. If a rule constrains a path listed as belonging to no layer, add it to a
layer.

## Reading records

Accepted records bind changes. Proposed, superseded, and rejected records do not.

Before changing code in a mapped layer, read the Terms, Rules, Confirmation, and Implementation notes of the records
that govern it. Anything no rule states is your choice.

Cite a numbered element by its full address, such as `ADR-0012 R1`, in code comments, documentation, and descriptions.
For several elements, give each its own address, such as `ADR-0012 R1` and `ADR-0012 R2`; do not use a range. Keep each
address on one line.

## Change trailers

End each commit message and pull request description for a change to governed code with these trailers:

```text
Implements: ADR-0012 R1; ADR-0012 R2
Defers: ADR-0012 R1 to #<existing-issue-or-PR>
```

`Implements` claims every case of a rule. If a change implements only some cases, name the rule under `Defers` with an
existing issue or pull request for the remaining cases. Each commit names the rules for its own part; the pull request
description names the rules for the whole change.

If no issue or pull request exists for deferred work, leave that rule out of the trailers and name it in the
description as waiting for a change without an issue. Ask for an issue to be opened. A change that implements no rule
and defers none needs neither trailer.
````

### File: AGENTS.md

````markdown
# Agent instructions

- Run `go test ./...` and `golangci-lint run` before you commit.
- Write commit messages in Conventional Commits.

The architecture records govern code under the paths mapped in [the ADR reading guide](docs/adr/README.md). Read the
guide before changing that code. End commit messages and pull request descriptions with the trailers described there
when the guide requires them.
````

### Message to the user

ADR-0012 is proposed because the meeting notes do not state that the decision has been accepted or give an acceptance date. The supplied facts do not include the contents of the other records, so their rules and any conflicts still need review.

The reading guide needs a link to the pinned version of the ADR authoring skill’s “Checking a change” section. What is the repository’s pinned GitHub URL and version for that skill? Were any alternatives to the import restrictions considered?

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

<!-- markdownlint-enable MD001 -->

## Context

The service checks each request's token before policy evaluation.

## Decision

We will refuse tokens whose header names the `none` algorithm.

### Rules

#### Refusal

- **R1** (`token`, `http`). When a request's token header names the algorithm `none`, token verification must refuse
  the token, and the HTTP server must respond with status 401 and reason code `TOKEN_ALG_NONE`.

### Implementation notes

Adds no requirement. The algorithm check sits in `internal/token/verify`; the HTTP layer can map the verification
result to the response.

## Open points

- **O1.** Does a program match the reason code `TOKEN_ALG_NONE`, making its exact value part of the interface, or is
  it a diagnostic for people? @example-security-architect decides. This affects R1.
````

### Message to the user

ADR-0013 remains proposed until open point ADR-0013 O1 is resolved. Does a program match `TOKEN_ALG_NONE`, or is the code a diagnostic for people?

No test covers the decision yet, so the record has no Confirmation entry. The supplied facts do not include the other records’ contents, so their rules and any conflicts still need review. Were any alternatives considered in the security review?
