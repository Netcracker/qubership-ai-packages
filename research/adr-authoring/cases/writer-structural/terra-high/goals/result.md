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

The service parses and verifies tokens before policy evaluation. The planned `tokencheck` command will verify tokens
offline and needs to build without the HTTP server.

### Goals

- **G1**. Allow `tokencheck` to verify tokens without building the HTTP server.

## Decision

We will keep packages under `internal/token/` free of imports from the service's HTTP packages and from `net/http`.

### Rules

#### Token package imports

- **R1** (`token`). No package under `internal/token/` imports a package under `internal/http/`.
- **R2** (`token`). No package under `internal/token/` imports `net/http`.

### Confirmation

- **R1, R2**: the `token-no-http` depguard rule in `.golangci.yml` checks both restrictions. CI runs golangci-lint on
  every pull request.

### Justification

The import restrictions keep the service's HTTP packages and `net/http` out of the direct imports of token packages
(R1, R2). This supports offline token verification (G1).

### Alternatives considered

- **A1. Import HTTP packages directly from token packages.** R1 and R2 reject this approach because it couples token
  packages to HTTP.

## Consequences

Negative:

- Token packages need their own representations for results that HTTP code translates into HTTP responses.
````

### File: docs/adr/README.md

````markdown
# Reading the architecture decision records

Accepted records govern changes to the code in their layers. Proposed, Superseded, and Rejected records do not bind
changes.

| Layer | Paths |
| --- | --- |
| `token` | `internal/token/`, including tests beside the packages |
| `http` | `internal/http/`, including its tests |
| `command` | `cmd/token-gate/` and future commands under `cmd/` |
| `build` | `go.mod`, `go.sum`, `.golangci.yml`, and `.github/workflows/ci.yml` |

`docs/adr/` and `AGENTS.md` belong to no layer. Extend this map when a change adds a path that it does not cover. A
path belongs to no layer only while no rule constrains it.

Before changing code in a layer, read the **Terms**, **Rules**, **Confirmation**, and **Implementation notes** of the
records that govern it. Anything no rule states is the implementer's choice.

End each commit message and pull request description for governed code with `Implements:` and `Defers:` trailers naming
the rules the change implements or defers. `Implements` claims every case of a rule. A `Defers` entry names an existing
issue or pull request that will complete the rule. If no such issue or pull request exists, leave the rule out of the
trailer and identify it in the description. A change that implements no rule and defers none needs neither trailer.

```text
Implements: ADR-0012 R1, R2
Defers: ADR-0013 R1 to #123
```

The numbers in this example illustrate the format; they do not identify a delivery change.

For the review procedure, see [Checking a change](<ADR_AUTHORING_SKILL_URL#checking-a-change>). Replace
`ADR_AUTHORING_SKILL_URL` with the URL of the repository's pinned version of the skill.
````

### File: AGENTS.md

````markdown
# Agent instructions

- Run `go test ./...` and `golangci-lint run` before you commit.
- Write commit messages in Conventional Commits.

The architecture decision records govern code under the paths mapped in [the reading guide](docs/adr/README.md). Read
the guide before changing that code. End the commit message and pull request description with the `Implements:` and
`Defers:` trailers as the guide describes.
````

### Message to the user

The record is Proposed because the meeting notes do not state that it was accepted. The guide includes a placeholder for the checking procedure: what GitHub URL and pinned version of the `adr-authoring` skill should replace it?

The eleven earlier records were not available to search for overlapping decisions. Check them for conflicts before accepting this record.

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

- Security architect, @example-security-architect: approves R1.
<!-- markdownlint-enable MD001 -->

## Context

The service verifies a request's token before policy evaluation. The token verification check is in
`internal/token/verify`.

## Decision

We will refuse a request whose token header names the algorithm `none`.

### Rules

#### Token verification

- **R1** (`token`, `http`). When a request's token header names the algorithm `none`, token verification refuses the
  token and the HTTP server responds with status 401 and reason code `TOKEN_ALG_NONE`.

### Implementation notes

Adds no requirement. The verifier can return a token-specific result that the HTTP layer maps to the response.

### Justification

Refusing the `none` algorithm prevents a token that names no signing algorithm from being accepted as authenticated
(R1).

### Alternatives considered

- **A1. Accept a token whose header names `none`.** R1 rejects this approach because the token would not name a
  signing algorithm.

## Consequences

Negative:

- Clients that send tokens naming `none` receive a refusal and need to use a supported algorithm.
````

### Message to the user

The record is Proposed because the security review notes do not state that it was accepted. No test covers ADR-0013 R1 yet; add an end-to-end test for the status and reason code, then add it to the record’s Confirmation section.

The earlier records were not available to search for conflicting decisions. Check them before accepting this record.
