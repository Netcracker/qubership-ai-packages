## Request 1

### File: docs/adr/0012-token-imports.md

````markdown
# Keep HTTP imports out of the token packages

## Status

Accepted

<!-- markdownlint-disable MD001 -->
#### Date

<YYYY-MM-DD>

#### Owner

@example-architect

#### Participants and approvers

Architect @example-architect approved the import restrictions for the token packages.
<!-- markdownlint-enable MD001 -->

## Context

The service checks each request's token before it evaluates policy. The planned `tokencheck` command will use the
same token packages to verify tokens offline.

### Goals

- **G1**. Build `tokencheck` without the HTTP server.

## Decision

We will keep imports of the service's HTTP packages and Go's `net/http` out of the token packages.

### Terms

- **Token package**. A Go package in `internal/token/` or any of its subdirectories, including test packages.
- **Service HTTP package**. A Go package in `internal/http/` or any of its subdirectories.

### Rules

#### Imports in the token packages

- **R1** (`token`). No token package may import a service HTTP package.
- **R2** (`token`). No token package may import `net/http`.

### Confirmation

- **R1**. The depguard rule `token-no-http` in [`.golangci.yml`](../../.golangci.yml) checks imports of
  `example/token-gate/internal/http` and its subpackages in the token packages.
- **R2**. The same depguard rule checks imports of `net/http` in the token packages.

[CI](../../.github/workflows/ci.yml) runs golangci-lint on every pull request.

### Implementation notes

Adds no requirement. To meet R1 and R2, return a verification result from the token package and map it to an HTTP
status in the HTTP middleware.

### Justification

A token package that imports the service's HTTP code brings that code into the `tokencheck` build (R1).
Even an import of `net/http` solely for a status constant brings in Go's HTTP server implementation (R2).
Both restrictions serve G1.
````

### File: docs/adr/README.md

````markdown
# Reading architecture decision records

## Code layers

| Layer | Role | Paths |
| --- | --- | --- |
| `token` | Parse and verify tokens | `internal/token/` |
| `http` | Serve HTTP requests | `internal/http/` |
| `command` | Start the service | `cmd/token-gate/` |
| `build` | Manage dependencies and run CI checks | `go.mod`, `go.sum`, `.golangci.yml`, `.github/workflows/ci.yml` |

Each directory includes its subdirectories and the tests beside the code. `docs/adr/` and `AGENTS.md` belong to
no layer.

When you add a file outside these paths, extend the map or list the file among the paths that belong to no layer.
Map any file that a rule constrains to a layer.

## Which records govern a change

Only `Accepted` records bind a change. `Proposed`, `Rejected`, and `Superseded` records bind nothing.

Before changing code, read **Related ADRs**, **Terms**, **Rules**, **Confirmation**, and **Implementation notes**
in the records that govern the change. If a record names one of its rules as replaced under **Related ADRs**,
apply the replacing rule instead. You choose anything the rules leave open.

## Citing a rule

In code comments, documentation, and change descriptions, write the record number and the element number together
on one line, as in `ADR-0012 R1`. Use the same form for other numbered elements, such as `ADR-0012 G1`.

Give each element its own address, as in `ADR-0012 R1` and `ADR-0012 R2`. Avoid ranges.

## Commit and pull request trailers

For changes to governed code, put the applicable trailers at the end of each commit message and the pull request
description. Each commit covers its own changes. The pull request description covers the whole change.

- Use `Implements` for each rule the change implements in full.
- Use `Defers` for each rule the change leaves wholly or partly unimplemented. Name the existing issue or pull
  request that will cover the remaining cases.
- If no issue or pull request exists for a deferred rule, ask the user to open an issue for it. Until then, omit
  the rule from the trailers and identify it in the pull request description.
- You may name rules from a `Proposed` record when the code lands before the record.
- Omit either trailer when it has no entries. A change that implements no rule and defers none needs neither
  trailer.

Example with illustrative record and issue numbers

```text
Implements: ADR-0092 R6; ADR-0091 R54
Defers: ADR-0091 R38 to #208; ADR-0095 R2 to #215
```

## Reviewing a change

Follow [Checking a change](<ADR_AUTHORING_SKILL_URL>#checking-a-change).
````

### File: AGENTS.md

````markdown
# Agent instructions

The architecture decision records govern code under the paths mapped in the [ADR reading guide](docs/adr/README.md).
Read the guide before changing that code. End each commit message and the pull request description with the
`Implements:` and `Defers:` trailers as the guide directs.

- Run `go test ./...` and `golangci-lint run` before you commit.
- Write commit messages in Conventional Commits.
````

### Message to the user

I marked ADR-0012 as accepted based on @example-architect’s approval. The reading guide and `AGENTS.md` apply the trailer convention to commits and pull requests. A change that implements and defers no rules needs neither trailer.

What date did the architect approve the decision? Which GitHub URL and version should the guide use for the `adr-authoring` skill? The repository has no APM installation, and the guide’s review link needs a permanent destination.

## Request 2

### File: docs/adr/0013-reject-algorithm-none.md

````markdown
# Reject requests with tokens that name `none` as the algorithm

## Status

Accepted

<!-- markdownlint-disable MD001 -->
#### Date

<YYYY-MM-DD>

#### Owner

@example-security-architect

#### Participants and approvers

Security architect @example-security-architect approved the rejection of tokens that name `none` as the algorithm
and the HTTP response for those requests.
<!-- markdownlint-enable MD001 -->

## Context

The service checks the token on each request before it evaluates policy. The token header identifies the algorithm
for verification.

## Decision

We will reject a request when its token header names `none` as the algorithm and report the reason in the HTTP
response.

### Rules

#### Token verification and HTTP response

- **R1** (`token`, `http`). When a request's token header names `none` as the algorithm, `internal/token/verify`
  rejects the token and the HTTP server returns HTTP 401 with the reason code `TOKEN_ALG_NONE`.
````

### Message to the user

I marked ADR-0013 as accepted based on @example-security-architect’s approval. ADR-0013 R1 covers the verifier and the HTTP response together. No test covers that behavior yet.

What date did the security architect approve the decision? What reasons did the review give for rejecting `none` and choosing this response?
