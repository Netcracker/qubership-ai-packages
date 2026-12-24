## Request 1

### File: docs/adr/0012-keep-http-out-of-token-packages.md

````markdown
# Keep HTTP imports out of token packages

## Status

Accepted

<!-- markdownlint-disable MD001 -->
#### Owner

@example-architect

#### Participants and approvers

@example-architect, architect, approved the import restrictions.

#### Related ADRs

None
<!-- markdownlint-enable MD001 -->

## Context

The service parses and verifies tokens before evaluating policy. The team plans to reuse token verification in
`tokencheck`, a command-line tool that verifies tokens offline.

### Goals

- **G1**. Build `tokencheck` without the HTTP server.

## Decision

We will keep the token packages independent of the service's HTTP packages and Go's `net/http` package.

### Terms

- **Token package**. Any Go package in `internal/token/` or a subdirectory, including test packages.
- **HTTP package**. Any Go package in `internal/http/` or a subdirectory of that directory in `example/token-gate`.

### Rules

#### Imports

- **R1** (`token`). No token package may import an HTTP package.
- **R2** (`token`). No token package may import `net/http`.

### Confirmation

- **R1**. The depguard rule `token-no-http` in [`.golangci.yml`](../../.golangci.yml) flags imports of HTTP packages
  by token packages. [CI](../../.github/workflows/ci.yml) runs golangci-lint on every pull request.
- **R2**. The same depguard rule, `token-no-http`, flags imports of `net/http` by token packages.

### Justification

An import of a service HTTP package can pull the server into the `tokencheck` build (R1, G1). An import of `net/http`
can bring in Go's HTTP server even when the token packages use only an HTTP status code (R2, G1).
````

### File: docs/adr/README.md

````markdown
# Reading architecture decision records

## Layers

| Layer | Role | Paths |
| --- | --- | --- |
| `token` | Parse and verify tokens | `internal/token/` |
| `http` | Serve HTTP requests, including middleware and handlers | `internal/http/` |
| `service` | Start the service | `cmd/token-gate/` |
| `build` | Manage Go dependencies and run checks | `go.mod`, `go.sum`, `.golangci.yml`, `.github/workflows/ci.yml` |

Each directory includes its subdirectories. Tests beside the code belong to the same layer.

`docs/adr/` and `AGENTS.md` belong to no layer. When you add a path that neither list covers, extend the layer map
or the list of paths outside the layers. If a rule constrains a file, map it to a layer.

## Which records govern a change

`Accepted` records govern the change. `Proposed`, `Rejected`, and `Superseded` records do not.

For each record that governs the code you're changing, read **Terms**, **Rules**, **Confirmation**, and
**Implementation notes**. You can choose how to handle anything the rules leave open.

## How to cite a rule

In code comments, documentation, commit messages, and pull request descriptions, write the record number with its
leading zeros, one space, and the rule number. Keep the whole address on one line, as in `ADR-0012 R1`.

Give each rule its own address, as in `ADR-0012 R1` and `ADR-0012 R2`. Avoid ranges. Use the same format for other
numbered entries, such as `ADR-0012 G1`.

## Commit and pull request trailers

End each commit message and pull request description for a change to mapped code with the applicable trailers.
Each commit covers its own changes. The pull request description covers the whole change.

- `Implements:` lists rules the change implements in every case.
- `Defers:` lists rules the change leaves wholly or partly for later. Give each rule an existing issue or pull
  request that covers the remaining work.

Separate entries with semicolons. For example, if issue `#208` covers the remaining work on `ADR-0012 R2`, use:

```text
Implements: ADR-0012 R1
Defers: ADR-0012 R2 to #208
```

If a rule has no issue or pull request yet, name it in the description and leave it out of `Defers:`. Omit an
empty trailer. A change that implements no rule and leaves no rule for later needs neither trailer.

## Review

Follow [Checking a change](<URL of the pinned adr-authoring SKILL.md on GitHub>#checking-a-change).
````

### File: AGENTS.md

````markdown
# Agent instructions

- Run `go test ./...` and `golangci-lint run` before you commit.
- Write commit messages in Conventional Commits.

The architecture decision records govern code under the paths mapped in [docs/adr/README.md](docs/adr/README.md).
Read the guide before changing that code. End the commit message and the pull request description with the
applicable `Implements:` and `Defers:` trailers as the guide specifies.
````

### Message to the user

I marked ADR-0012 as `Accepted` based on the architect’s approval. What date did the architect approve the decision?

The guide’s review link needs a repository and version. Which GitHub URL and revision should it use for `adr-authoring/SKILL.md`?

I mapped the service entry point and build files alongside the token and HTTP packages. The guide requires trailers when a change implements or defers a rule. The team’s wording covers every change to governed code. Should changes that do neither also carry both trailers with empty values?

## Request 2

### File: docs/adr/0013-reject-tokens-with-algorithm-none.md

````markdown
# Reject tokens that declare the algorithm `none`

## Status

Accepted

<!-- markdownlint-disable MD001 -->
#### Owner

@example-security-architect

#### Participants and approvers

@example-security-architect, security architect, approved the rejection of tokens that declare `none`.

#### Related ADRs

None
<!-- markdownlint-enable MD001 -->

## Context

The service checks each request's token before evaluating policy. A token that declares `none` as its algorithm
provides no signature for the verifier to check.

## Decision

We will reject tokens that declare `none` during token verification and report the reason to the HTTP client.

### Rules

#### Token verification

- **R1** (`token`, `http`). When a request's token header names `none` as the algorithm, `internal/token/verify`
  must reject the token and the HTTP server must return HTTP 401 with reason code `TOKEN_ALG_NONE`.
````

### Message to the user

I marked ADR-0013 as `Accepted` based on the security architect’s approval. What date did the architect approve the decision?

ADR-0013 R1 covers the verifier’s rejection and the HTTP response as one check. No test covers it yet.
