## Request 1

### File: docs/adr/0012-token-imports.md

````markdown
# Keep HTTP imports out of token packages

## Status

Proposed

<!-- markdownlint-disable MD001 -->
#### Owner

@example-architect

#### Participants and approvers

Architect @example-architect approves the import restrictions.

#### Related ADRs

- [ADR-0011: Write logs as JSON lines](0011-structured-logs.md)
<!-- markdownlint-enable MD001 -->

## Context

The planned `tokencheck` command will reuse the service's token verification code to verify tokens offline.

### Goals

- **G1**. Build `tokencheck` without the service's HTTP server.

## Decision

We will keep token packages free of direct imports of the service's HTTP packages and Go's `net/http` package.

### Terms

- **Token package**: a Go package in `internal/token/` or any of its subdirectories, including test packages.
- **Service HTTP package**: a Go package in `internal/http/` or any of its subdirectories. Its import path is
  `example/token-gate/internal/http` or starts with `example/token-gate/internal/http/`.

### Rules

#### Imports in token packages

- **R1** (`token`). No token package imports a service HTTP package.
- **R2** (`token`). No token package imports `net/http`.

### Confirmation

- **R1**: the `depguard` rule `token-no-http` in [`.golangci.yml`](../../.golangci.yml) checks imports of service HTTP
  packages in token packages.
- **R2**: the same rule checks imports of `net/http` in token packages.

[CI](../../.github/workflows/ci.yml) runs `golangci-lint` on every pull request.

### Implementation notes

Adds no requirement. To meet R1 and R2, return a verification result from the token package and map it to an HTTP
status in the server.

### Justification

Importing a service HTTP package would bring that package into the build of any command that uses the importing token
package (R1, G1). Keeping `net/http` out of token packages lets `tokencheck` reuse verification without relying on
HTTP types (R2).
````

### File: docs/adr/README.md

````markdown
# Architecture decision records

## Layers

| Layer | Paths |
| --- | --- |
| `token` | `internal/token/` |
| `http` | `internal/http/` |
| `service` | `cmd/token-gate/` |
| `build` | `go.mod`, `go.sum`, `.golangci.yml`, `.github/workflows/ci.yml` |

Each directory includes its subdirectories and the tests beside the code. `docs/adr/` and `AGENTS.md` belong to no
layer. When you add a path this guide doesn't cover, extend the layer map or the list of paths outside the layers.
Assign every file that a rule constrains to a layer.

## Which rules apply

Only `Accepted` records bind a change. `Proposed`, `Rejected`, and `Superseded` records bind nothing.

Before changing code, read **Related ADRs**, **Terms**, **Rules**, **Confirmation**, and **Implementation notes**
in the records that govern it. If a record names one of its rules as replaced under **Related ADRs**, apply the
replacement instead. An exception that points to another rule applies only while that rule binds the change.

You choose anything the rules leave open.

## Cite numbered elements

In code comments, documentation, commit messages, and pull request descriptions, give each numbered element its
full address on one line. Use the record number with four digits, a space, and the element number, as in
`ADR-0012 R1` or `ADR-0012 G1`.

Repeat the record number for each element. Write `ADR-0012 R1` and `ADR-0012 R2` instead of a range.

## End changes with trailers

For changes to code governed by a binding record, put the trailers at the end of each commit message and the pull
request description. Cover each commit's own changes in its message and the whole change in the pull request
description. Reviewers use the pull request description.

Use `Implements` for rules the change meets in every case. Use `Defers` for rules the change leaves wholly or partly
out. Name the existing issue or pull request that will cover the remaining cases. You can also name rules from a
`Proposed` record about the code.

If a deferred rule has no issue or pull request yet, ask the user to open an issue for that rule. Leave the rule out
of the trailers and name it in the description as waiting for a change without an issue.

Omit a trailer when it has no entries. If the change brings no rule and leaves none out, as in a refactoring that
preserves every rule, omit both trailers.

Example with illustrative record and issue numbers:

```text
Implements: ADR-0092 R6; ADR-0092 R8; ADR-0091 R54
Defers: ADR-0091 R38 to #208; ADR-0095 R2 to #215
```

## Check a change

[Checking a change](<URL of the adr-authoring skill at the pinned GitHub revision>#checking-a-change)
````

### File: AGENTS.md

````markdown
# Agent instructions

- Run `go test ./...` and `golangci-lint run` before you commit.
- Write commit messages in Conventional Commits.

The architecture decision records govern code under the paths mapped in [the ADR reading guide](docs/adr/README.md).
Read the guide before changing that code. End each commit message and the pull request description with the
`Implements:` and `Defers:` trailers as the guide directs.
````

### Message to the user

ADR-0012 is `Proposed` pending the acceptance date. Did the team accept the decision at the architecture meeting? If so, on what date?

Which GitHub URL and pinned revision should the reading guide use for `Checking a change`? The link contains a placeholder because the repository has no local copy of the skill or supplied revision.

## Request 2

### File: docs/adr/0013-refuse-algorithm-none.md

````markdown
# Refuse tokens that specify `none` as the algorithm

## Status

Proposed

<!-- markdownlint-disable MD001 -->
#### Owner

@example-security-architect

#### Participants and approvers

Security architect @example-security-architect approves the refusal policy.

#### Related ADRs

- [ADR-0011: Write logs as JSON lines](0011-structured-logs.md)
<!-- markdownlint-enable MD001 -->

## Context

The service checks each request's token before policy evaluation.

## Decision

We will refuse tokens whose headers specify `none` as the algorithm and report the reason to the HTTP caller.

### Rules

#### Verification and HTTP response

- **R1** (`token`, `http`). When a request's token header specifies `none` as the algorithm, `internal/token/verify`
  refuses the token and the HTTP server returns HTTP 401 with the reason code `TOKEN_ALG_NONE`.
````

### Message to the user

ADR-0013 is `Proposed` pending the acceptance date. Did the team accept the decision at the security review? If so, on what date?

No test covers ADR-0013 R1 yet. When a test lands, we can add it under `Confirmation`.
