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

Architect: @example-architect approves this decision.
<!-- markdownlint-enable MD001 -->

## Context

The planned `tokencheck` command will verify tokens offline and needs to build without the HTTP server.

## Decision

We will keep packages under `internal/token/` free of imports from the service's HTTP packages and from `net/http`.

### Rules

#### Imports

- **R1** (`token`). No package under `internal/token/` imports a package under `internal/http/`.
- **R2** (`token`). No package under `internal/token/` imports `net/http`.

### Confirmation

- **R1**: the `token-no-http` depguard rule in `.golangci.yml`, run by CI.
- **R2**: the `token-no-http` depguard rule in `.golangci.yml`, run by CI.

### Implementation notes

Adds no requirement. Token packages can return domain results that the HTTP layer maps to HTTP responses.

### Justification

The import restrictions let `tokencheck` reuse token verification without depending directly on the HTTP server or
`net/http` (R1, R2).
````

### File: docs/adr/README.md

````markdown
# Architecture decision records

## Layers

Each test beside its code belongs to that code's layer.

| Layer | Paths |
| --- | --- |
| `token` | `internal/token/` |
| `http` | `internal/http/` |
| `command` | `cmd/token-gate/` and other directories under `cmd/` |
| `build` | `go.mod`, `go.sum`, `.golangci.yml`, `.github/workflows/` |

`docs/adr/` and `AGENTS.md` belong to no layer. When a change adds a path that this map does not cover, extend a layer
or the list of paths that belong to no layer. A path belongs to no layer only while no rule constrains it.

## Reading records

Rules in accepted records bind changes. Proposed, rejected, and superseded records do not bind changes.

Before changing code in a layer, read the **Related ADRs**, **Terms**, **Rules**, **Confirmation**, and
**Implementation notes** of records that govern it. A rule that its own record names as replaced under **Related ADRs**
does not apply; the replacing rule governs instead. Anything no rule states is the implementer's choice.

Use the whole address of a numbered element in code comments, documentation, and descriptions: `ADR-0012 R1`. Give
each element its own address, as in `ADR-0012 R1; ADR-0012 R2`, and keep each address on one line. Do not use a range.

## Change trailers

End the commit message and pull request description for a change to governed code with `Implements:` and `Defers:`
trailers when the change brings or defers rules. For example:

```text
Implements: ADR-0012 R1; ADR-0012 R2
Defers: ADR-0091 R38 to #208
```

`Implements` claims every case of a rule. If a change brings only some cases, name the rule under `Defers` with the
existing issue or pull request that will bring the rest. Each `Defers` target must exist; do not use a placeholder.
If no target exists, ask the user to open an issue. Otherwise, leave the rule out of the trailers and note the gap in
the pull request description.

In a pull request with several commits, each commit carries the trailers for its own part, and the pull request
description carries them for the whole change. A change that brings no rule and leaves none out carries neither trailer.
Trailers may also name rules of proposed records.

## Checking a change

Use the **Checking a change** procedure in the version of the `adr-authoring` skill pinned by the repository.
````

### File: AGENTS.md

````markdown
# Agent instructions

- Run `go test ./...` and `golangci-lint run` before you commit.
- Write commit messages in Conventional Commits.

The architecture decision records govern code under the paths mapped in
[the ADR reading guide](docs/adr/README.md). Read the guide before changing that code. End the commit message and pull
request description with the trailers specified by the guide.
````

### Message to the user

ADR-0012 is proposed. What was the decision’s acceptance date? The architect’s approval is recorded, but the meeting date was not supplied.

Which version and GitHub location of the `adr-authoring` skill should the reading guide link to? The repository has no APM installation or supplied skill pin.

Please also check the existing ADRs for decisions on token and HTTP dependencies. Their contents were not supplied, so I could not check for conflicts. Were any alternatives considered that should be recorded?

## Request 2

### File: docs/adr/0013-refuse-tokens-with-the-none-algorithm.md

````markdown
# Refuse tokens with the `none` algorithm

## Status

Proposed

<!-- markdownlint-disable MD001 -->
#### Owner

@example-security-architect

#### Participants and approvers

Security architect: @example-security-architect approves this decision.
<!-- markdownlint-enable MD001 -->

## Context

The service checks each request's token before policy evaluation.

## Decision

We will refuse tokens whose header names the `none` algorithm.

### Rules

#### Token verification

- **R1** (`token`, `http`). When a token's header names the algorithm `none`, token verification refuses the token,
  and the HTTP service responds with status 401 and reason code `TOKEN_ALG_NONE`.

### Implementation notes

Adds no requirement. The check can live in `internal/token/verify`, with the HTTP layer mapping the verification
result to the response required by R1.
````

### Message to the user

ADR-0013 is proposed. What was the security review’s acceptance date?

No test was supplied for ADR-0013 R1, so the record has no confirmation entry for it. Please add a test covering the verification result and HTTP response, then add the test to the record’s **Confirmation** section.

Please check the existing ADRs for decisions on token algorithms and authentication failures; their contents were not supplied. Were any alternatives considered that should be recorded?
