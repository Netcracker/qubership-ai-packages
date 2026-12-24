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

Approver: @example-architect

#### Related ADRs

None
<!-- markdownlint-enable MD001 -->

## Context

The planned `tokencheck` command will verify tokens offline and needs to build without the HTTP server.

### Goals

- **G1**. Let `tokencheck` reuse token verification without building the HTTP server.

## Decision

We will keep packages under `internal/token/` independent of the service's HTTP packages and `net/http`.

### Rules

#### Token package imports

- **R1** (`token`). A package under `internal/token/` does not import a package under `internal/http/`.
- **R2** (`token`). A package under `internal/token/` does not import `net/http`.

### Confirmation

- **R1**: the depguard rule `token-no-http` in `.golangci.yml`, run by CI, checks imports from `internal/token/`.
- **R2**: the depguard rule `token-no-http` in `.golangci.yml`, run by CI, checks imports from `internal/token/`.

### Implementation notes

Adds no requirement. Token packages can return domain results that the HTTP layer maps to HTTP responses.

### Justification

The import restrictions keep direct dependencies on the HTTP server and `net/http` out of token packages (R1, R2),
supporting offline reuse (G1).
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
| `build` | `go.mod`, `go.sum`, `.golangci.yml`, `.github/workflows/` |

`docs/adr/` and `AGENTS.md` belong to no layer. When a change adds a path that this map does not cover, extend the map
or the list of paths that belong to no layer. A path belongs to no layer only while no rule constrains it.

## Reading records

Rules in `Accepted` records bind changes. Rules in `Proposed`, `Rejected`, and `Superseded` records do not bind changes.
A rule that its own record names as replaced under **Related ADRs** does not apply; the replacing rule governs instead.

Before changing code in a mapped layer, read **Related ADRs**, **Terms**, **Rules**, **Confirmation**, and
**Implementation notes** in the records that govern it. Anything no rule states is the implementer's choice.

An accepted record without numbered rules remains binding. A check reports it as unchecked.

## Citations

In code comments, documentation, and descriptions, cite a numbered element with its full address, such as
`ADR-0012 R1`. Keep each address on one line. Cite each element separately, as in
`ADR-0012 R1, ADR-0012 R2`, rather than using a range.

## Change trailers

A change to code under a mapped path ends each commit message and the pull request description with `Implements` and
`Defers` trailers when it brings or defers rules. Each commit names the rules in its own part; the pull request
description names the rules for the whole change. For example:

```text
Implements: ADR-0012 R1; ADR-0012 R2
Defers: ADR-0013 R1 to #208
```

The issue number in the example is illustrative. A `Defers` target must be an existing issue or pull request.

`Implements` claims every case of a rule. If a change brings only some cases, name the rule under `Defers` with the
existing issue or pull request that will bring the rest. If no such change exists, ask for an issue, leave the rule out
of the trailers, and say in the description which rule waits for a change that has no issue yet. A trailer may name a
rule in a `Proposed` record. A change that brings no rule and leaves none out, such as a refactoring or a fix that
keeps every rule met, carries neither trailer.

## Checking a change

Follow [Checking a change](/private/var/folders/hq/dhvxggnd1gv0fpmt8lg8xzkc0000gn/T/run_skill_case-ir0jjqw4/skills/adr-authoring/SKILL.md#checking-a-change).
````

### File: AGENTS.md

````markdown
# Agent instructions

- Run `go test ./...` and `golangci-lint run` before you commit.
- Write commit messages in Conventional Commits.

The architecture records govern code under the paths mapped in [the ADR reading guide](docs/adr/README.md). Read the
guide before changing that code. End the commit message and pull request description with the trailers the guide
requires.
````

### Message to the user

ADR-0012 records the import restrictions, and the guide adds the agreed trailer process. The record is `Proposed`: the architect’s approval is known, but the acceptance date and explicit acceptance are not.

The guide’s checking link points to the supplied local skill file. Which pinned GitHub version should replace it for repository readers?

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

Approver: @example-security-architect

#### Related ADRs

None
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

ADR-0013 records the security decision. It remains `Proposed`: the security architect’s approval is known, but the acceptance date and explicit acceptance are not. No test covers ADR-0013 R1 yet, so the record has no Confirmation entry.
