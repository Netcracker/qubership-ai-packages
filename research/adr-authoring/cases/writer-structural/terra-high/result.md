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

- Architect: @example-architect, approver of this decision
<!-- markdownlint-enable MD001 -->

## Context

The planned `tokencheck` command will verify tokens offline and needs to build without the HTTP server.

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

- **R1**: the depguard rule `token-no-http` in `.golangci.yml`, run by CI.
- **R2**: the depguard rule `token-no-http` in `.golangci.yml`, run by CI.

### Justification

The import boundary supports offline token verification without bringing the HTTP server into the command's build
(R1, R2).
````

### File: docs/adr/README.md

````markdown
# Reading the architecture decision records

## Layers

| Layer | Paths |
| --- | --- |
| `token` | `internal/token/`, including its tests |
| `http` | `internal/http/`, including its tests |
| `command` | `cmd/token-gate/` |
| `build` | `go.mod`, `go.sum`, `.golangci.yml`, `.github/workflows/` |

`docs/adr/` and `AGENTS.md` belong to no layer. When a change adds a path that this map does not cover, extend the map
or the list of paths outside the layers.

## Binding records

Rules in `Accepted` records bind changes. `Proposed`, `Rejected`, and `Superseded` records do not bind changes. A rule
whose own record names it as replaced under Related ADRs no longer applies; the replacing rule governs instead.

Before changing code in a mapped layer, read the Related ADRs, Terms, Rules, Confirmation, and Implementation notes of
the records that govern it. Anything no rule states is the implementer's choice.

## Citations

Cite a numbered element with its full address, such as `ADR-0012 R1`. Give each element its own address, as in
`ADR-0012 R1` and `ADR-0012 R2`; do not use a range. Keep each address on one line. Use this form in code comments,
documentation, and change descriptions.

## Change trailers

End each commit message and pull request description for a change to governed code with the applicable trailers:

```text
Implements: ADR-0012 R1; ADR-0012 R2
Defers: ADR-0012 R1 to #208
```

The example issue number is illustrative. A `Defers` target must be an issue or pull request that exists.

`Implements` claims every case of a rule that the change brings. If a change brings only some cases, name the rule
under `Defers` with the issue or pull request that will bring the rest. If no such issue or pull request exists, ask
the user to open an issue; leave the rule out of the trailers and say in the description that it waits for a change
without an issue.

A commit carries the trailers for its own part. A pull request description carries them for the whole change. Trailers
may name rules in `Proposed` records. A change that brings no rule and leaves none out, such as a refactoring or a fix
that keeps every rule met, carries neither trailer.
````

### File: AGENTS.md

````markdown
# Agent instructions

- Run `go test ./...` and `golangci-lint run` before you commit.
- Write commit messages in Conventional Commits.

The architecture decision records govern code under the paths mapped in
[the ADR reading guide](docs/adr/README.md). Read the guide before changing that code, and end the commit message and
pull request description with the trailers it specifies.
````

### Message to the user

ADR-0012 is proposed; @example-architect is named as its approver. What date was the decision accepted?

The reading guide needs a link to the “Checking a change” section of a repository-available or pinned version of the ADR authoring skill. Where should that version live?

## Request 2

### File: docs/adr/0013-refuse-tokens-with-algorithm-none.md

````markdown
# Refuse tokens with algorithm `none`

## Status

Proposed

<!-- markdownlint-disable MD001 -->
#### Owner

@example-security-architect

#### Participants and approvers

- Security architect: @example-security-architect, approver of this decision
<!-- markdownlint-enable MD001 -->

## Context

The service checks each request's token before policy evaluation.

## Decision

We will refuse a token whose header names the algorithm `none`.

### Rules

#### Token verification

- **R1** (`token`, `http`). When a request's token header names the algorithm `none`, the verifier in
  `internal/token/verify` rejects the token, and the HTTP server responds with status 401 and reason code
  `TOKEN_ALG_NONE`.
````

### Message to the user

ADR-0013 is proposed; @example-security-architect is named as its approver. What date was the decision accepted?

No test covers ADR-0013 R1 yet. Add a test that verifies the rejection and HTTP response, then record the check under Confirmation.
