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

Architect: @example-architect, approves this decision
<!-- markdownlint-enable MD001 -->

## Context

The planned `tokencheck` command will verify tokens offline and needs to build without the HTTP server.

### Goals

- **G1**. Let `tokencheck` verify tokens without building the HTTP server.

## Decision

We will keep packages under `internal/token/` independent of the service's HTTP packages and `net/http`.

### Rules

#### Imports

- **R1** (`token`). Packages under `internal/token/` do not import packages under `internal/http/`.
- **R2** (`token`). Packages under `internal/token/` do not import `net/http`.

### Confirmation

- **R1**: the depguard rule `token-no-http` in `.golangci.yml` checks imports from `internal/http/`.
- **R2**: the depguard rule `token-no-http` in `.golangci.yml` checks imports of `net/http`.

CI runs golangci-lint on every pull request.

### Justification

The import boundary lets the planned offline command reuse token verification without depending directly on the HTTP
server or `net/http` (R1, R2; G1).
````

### File: docs/adr/README.md

````markdown
# Architecture decision records

## Layers

| Layer | Paths |
| --- | --- |
| `token` | `internal/token/`, including its tests |
| `http` | `internal/http/`, including its tests |
| `command` | `cmd/token-gate/` |
| `build` | `go.mod`, `go.sum`, `.golangci.yml`, and `.github/workflows/ci.yml` |

Files under `docs/adr/` and `AGENTS.md` belong to no layer. When a change adds a file that this map does not cover,
extend a layer or the list of paths that belong to no layer.

## Binding records

Accepted records bind changes. Proposed, Superseded, and Rejected records do not.

Before changing code in a mapped layer, read the Terms, Rules, Confirmation, and Implementation notes of the records
that govern it. Anything no rule states is the implementer's choice.

## Citations

Cite a numbered element with the record number and element number on one line, for example `ADR-0012 R1`. Give each
element its own address: `ADR-0012 R1` and `ADR-0012 R2`. Do not use a range. Use this form in code comments,
documentation, and descriptions.

## Trailers

End the commit message and pull request description for every change to governed code with `Implements:` and `Defers:`
trailers. List each complete rule implemented by the change under `Implements`. List each rule left incomplete under
`Defers`, with an existing issue or pull request that will bring the remainder. For a change with several commits,
each commit describes its own part, and the pull request description describes the whole change.

For an empty trailer, use `none`. If a rule needs a follow-up and no issue or pull request exists, omit it from the
trailer and name it in the pull request description as waiting for a follow-up.
````

### File: AGENTS.md

````markdown
# Agent instructions

- Run `go test ./...` and `golangci-lint run` before you commit.
- Write commit messages in Conventional Commits.

The architecture decision records govern code under the paths mapped in [the reading guide](docs/adr/README.md).
Read the guide before changing that code. End the commit message and pull request description with the `Implements:`
and `Defers:` trailers described there.
````

### Message to the user

ADR-0012 records the import boundary as Proposed. The existing depguard rule confirms both rules.

The guide needs a link to the pinned version of the ADR authoring skill’s “Checking a change” section. Which GitHub URL and version should it use? The supplied repository facts do not identify a pin.

Please also check the existing records for conflicting decisions before accepting ADR-0012; their full contents were not supplied.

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

Security architect: @example-security-architect, approves this decision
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

## Open points

- **O1.** Does a program match the reason code `TOKEN_ALG_NONE`, making it part of the interface, or is it a diagnostic
  for people? @example-security-architect decides. The answer affects whether R1 retains the exact code.
````

### Message to the user

ADR-0013 remains Proposed until the reason-code question is resolved. No test covers ADR-0013 R1 yet; add a test that exercises the verifier and the HTTP response, then record the check under Confirmation.

Does a program match `TOKEN_ALG_NONE`, or is the code a diagnostic for people? If a program matches it, the exact code belongs in the rule.

Please check the existing records for conflicting decisions before accepting ADR-0013; their full contents were not supplied.
