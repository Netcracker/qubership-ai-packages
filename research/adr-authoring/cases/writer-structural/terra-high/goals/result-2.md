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

The service checks each request's token before policy evaluation. The planned `tokencheck` command will verify tokens
offline and needs to build without the HTTP server.

## Decision

We will keep packages under `internal/token/` free of imports from the service's HTTP packages and from `net/http`.

### Rules

#### Token package imports

- **R1** (`token`). A package under `internal/token/` must not import a package under `internal/http/`.
- **R2** (`token`). A package under `internal/token/` must not import `net/http`.

### Confirmation

- **R1, R2**: the depguard rule `token-no-http` in `.golangci.yml` checks these imports. CI runs golangci-lint on every
  pull request.

### Justification

The import restrictions keep the token packages independent of the service's HTTP packages and the standard HTTP
package (R1, R2). This supports reuse by the planned offline command.

### Alternatives considered

- **A1. Import HTTP packages directly from token packages.** R1 and R2 exclude those imports so the offline command can
  use the token packages without that coupling.

## Consequences

Negative:

- Token packages cannot use HTTP types directly; HTTP-specific translation belongs outside them.
````

### File: docs/adr/README.md

````markdown
# Architecture decision records

## Layers

Tests beside code belong to the same layer as that code.

| Layer | Paths |
| --- | --- |
| `token` | `internal/token/`, including `parse` and `verify` |
| `http` | `internal/http/` |
| `command` | `cmd/token-gate/` |
| `build` | `go.mod`, `go.sum`, `.golangci.yml`, `.github/workflows/ci.yml` |

`docs/adr/` and `AGENTS.md` belong to no layer. When a change adds a path that this map does not cover, extend a layer
or the list of paths that belong to no layer.

## Reading records

Accepted records bind changes. Proposed, Superseded, and Rejected records do not. Older accepted records without
numbered rules still record decisions, but the numbered-rule check cannot walk them.

Before changing code in a mapped layer, read the Terms, Rules, Confirmation, and Implementation notes of the records
that govern it. Anything no rule states is the implementer's choice.

## Change descriptions

End the commit message and pull request description for each change to governed code with `Implements:` and `Defers:`
trailers. Each commit describes its own part; the pull request description covers the whole change.

`Implements:` names each rule the change brings in full. `Defers:` names each rule the change leaves out and an existing
issue or pull request that will bring it. Cite rules with their record numbers, for example `ADR-0012 R1`. Use `none`
for a trailer with no entries.

If a rule is deferred and no issue or pull request exists for it, leave that rule out of the trailer and say in the
description that it has no issue yet. Open an issue for it.

## Checking a change

Follow [Checking a change](<ADR_AUTHORING_SKILL_URL_AT_PINNED_VERSION#checking-a-change>).
Replace this link with the URL of the repository's pinned version of the `adr-authoring` skill.
````

### File: AGENTS.md

````markdown
# Agent instructions

- Run `go test ./...` and `golangci-lint run` before you commit.
- Write commit messages in Conventional Commits.

The architecture decision records govern code under the paths mapped in [the reading guide](docs/adr/README.md).
Read the guide before changing that code. End the commit message and pull request description for each such change
with the `Implements:` and `Defers:` trailers described there.
````

### Message to the user

ADR-0012 is Proposed. The architect's approval is recorded, but the acceptance date and explicit acceptance were not supplied.

What is the URL and pinned version of the `adr-authoring` skill? Replace the placeholder link in the reading guide with that URL before merging.

The other accepted records were unavailable for review. Check them for decisions that overlap ADR-0012 before accepting it.

## Request 2

### File: docs/adr/0013-reject-none-token-algorithm.md

````markdown
# Reject tokens that name the none algorithm

## Status

Proposed

<!-- markdownlint-disable MD001 -->
#### Owner

@example-security-architect

#### Participants and approvers

- Security architect, @example-security-architect: approves R1.
<!-- markdownlint-enable MD001 -->

## Context

The service checks each request's token before policy evaluation. A token header can name `none` as its algorithm,
which indicates that the token has no signature.

## Decision

We will reject tokens whose header names the algorithm `none`.

### Rules

#### Token verification

- **R1** (`token`, `http`). When a request's token header names the algorithm `none`, token verification rejects the
  token and the HTTP server returns status 401 with reason code `TOKEN_ALG_NONE`.

### Implementation notes

Adds no requirement. The check belongs in `internal/token/verify`; the HTTP layer can translate the verification
result into the response.

### Justification

Rejecting the `none` algorithm prevents an unsigned token from passing this check (R1).

### Alternatives considered

- **A1. Accept a token whose header names `none`.** R1 excludes this behavior because the token has no signature to
  verify.

## Consequences

Negative:

- Clients that send tokens naming `none` cannot use those tokens to access the service.
````

### Message to the user

ADR-0013 is Proposed. The security architect's approval is recorded, but the acceptance date and explicit acceptance were not supplied. No test covers R1 yet; add a test that checks the response and reason code, then add it to the record's Confirmation section.

The other accepted records were unavailable for review. Check them for decisions that overlap ADR-0013 before accepting it.
