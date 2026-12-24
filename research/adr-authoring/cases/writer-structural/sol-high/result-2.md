## Request 1

### File: docs/adr/0012-keep-http-out-of-token-packages.md

````markdown
# Keep HTTP imports out of token packages

## Status

Accepted

<!-- markdownlint-disable MD001 -->
#### Date

<acceptance date>

#### Owner

@example-architect

#### Participants and approvers

Architect @example-architect approved the restrictions on imports by token packages.

#### Related ADRs

None
<!-- markdownlint-enable MD001 -->

## Context

The service parses and verifies tokens before policy evaluation. The planned `tokencheck` command will verify tokens
offline.

### Goals

- **G1**. Let `tokencheck` build without the HTTP server.

## Decision

We will keep imports of the service's HTTP packages and Go's `net/http` package out of token packages.

### Terms

- **Token package**. A Go package in `internal/token/` or any of its subdirectories.
- **HTTP package**. A Go package in `internal/http/` or any of its subdirectories.

### Rules

#### Imports by token packages

- **R1** (`token`). No token package imports an HTTP package.
- **R2** (`token`). No token package imports `net/http`.

### Confirmation

- **R1**. The depguard rule `token-no-http` in [`.golangci.yml`](../../.golangci.yml) checks imports of HTTP packages.
  [CI](../../.github/workflows/ci.yml) runs golangci-lint on every pull request.
- **R2**. The same depguard rule checks imports of `net/http`.

### Justification

A token package could pull the HTTP server into the `tokencheck` build through an HTTP package or through `net/http`
directly. Blocking both imports keeps those dependencies out of the token packages (G1, R1, R2).
````

### File: docs/adr/README.md

````markdown
# Reading the architecture decision records

## Layers

Use the paths of the files you change to find the layers to check. Tests beside the code belong to the same layer.

| Layer | Role | Paths |
| --- | --- | --- |
| `token` | Parse and verify tokens | `internal/token/` |
| `http` | Serve HTTP requests, run middleware, and handle requests | `internal/http/` |
| `service` | Start the service | `cmd/token-gate/` |
| `build` | Manage Go modules, lint the code, and run CI | `go.mod`, `go.sum`, `.golangci.yml`, `.github/workflows/ci.yml` |

`docs/adr/` and `AGENTS.md` belong to no layer. When you add a file outside these paths, extend the map or list the
path as belonging to no layer. Map any file that a rule constrains to a layer.

## Which rules apply

Only `Accepted` records bind a change. `Proposed`, `Rejected`, and `Superseded` records bind nothing.

For each record that governs the code you change, read **Related ADRs**, **Terms**, **Rules**, **Confirmation**, and
**Implementation notes** where present. If the record's **Related ADRs** names one of its rules as replaced, apply the
replacing rule instead. You choose how to handle anything the rules leave open.

## Cite a rule

In code comments, documentation, and change descriptions, write the full address of each numbered element on one
line. Use the record number with all four digits, a space, and the element number, as in `ADR-0012 R1` or
`ADR-0012 G1`.

Write each address separately, as in `ADR-0012 R1` and `ADR-0012 R2`. Avoid ranges and shared record numbers.

## Commit and pull request trailers

End each commit message and the pull request description with the applicable `Implements:` and `Defers:` trailers.
In a pull request with several commits, each commit covers its own changes and the description covers the whole
pull request.

- Use `Implements:` only when the change implements every case of a rule.
- Use `Defers:` for a rule the change leaves out or implements only in part. Name the existing issue or pull request
  that will cover the remaining cases.
- If no issue or pull request exists, ask the user to open an issue. Until then, omit the rule from the trailers and
  describe the gap in the pull request description. Never use a placeholder for a target.
- Omit both trailers when the change implements no rule and leaves none out, as in a refactoring that preserves
  every rule.

For example, if issue #208 covers the remaining work, the trailers would read:

```text
Implements: ADR-0012 R1
Defers: ADR-0012 R2 to #208
```

## Check a change

[Checking a change](<adr-authoring-skill-url>#checking-a-change)
````

### File: AGENTS.md

````markdown
# Agent instructions

- Run `go test ./...` and `golangci-lint run` before you commit.
- Write commit messages in Conventional Commits.

The architecture decision records govern code under the paths in the [ADR reading guide](docs/adr/README.md).
Read the guide before changing that code. End each commit message and the pull request description with the
`Implements:` and `Defers:` trailers as the guide directs.
````

### Message to the user

ADR-0012 records the approved import restrictions and identifies the existing CI check for both rules. The reading guide and `AGENTS.md` cover the team’s trailer agreement. The guide omits both trailers when a change implements no rule and leaves none out. Does the team want both trailers even for those changes?

What date did @example-architect approve the decision? Which versioned URL should the guide use for the `adr-authoring` skill? The repository has no APM installation or supplied version pin. Replace `<acceptance date>` and `<adr-authoring-skill-url>` before merging.

## Request 2

### File: docs/adr/0013-refuse-tokens-with-algorithm-none.md

````markdown
# Refuse tokens whose header names the algorithm `none`

## Status

Accepted

<!-- markdownlint-disable MD001 -->
#### Date

<acceptance date>

#### Owner

@example-security-architect

#### Participants and approvers

Security architect @example-security-architect approved the refusal and the HTTP response.

#### Related ADRs

None
<!-- markdownlint-enable MD001 -->

## Context

The service checks each request's token before policy evaluation. The algorithm `none` provides no signature for the
verifier to check.

## Decision

We will refuse tokens whose header names the algorithm `none` and return HTTP 401 with reason code `TOKEN_ALG_NONE`.

### Rules

#### Token verification and HTTP response

- **R1** (`token`, `http`). When a request's token header names the algorithm `none`, the verifier refuses the token
  and the HTTP server returns status `401` with reason code `TOKEN_ALG_NONE`.

### Implementation notes

Adds no requirement. For R1, the check in `internal/token/verify` can report the refusal to the HTTP middleware,
which can map it to the response.
````

### Message to the user

ADR-0013 records the approved refusal and HTTP response as one rule across the token and HTTP layers. No test covers ADR-0013 R1 yet. I recommend an HTTP test that sends a token with algorithm `none` and checks both the status and reason code.

What date did @example-security-architect approve the decision? Replace `<acceptance date>` before merging.
