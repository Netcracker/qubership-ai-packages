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

Architect @example-architect approved the import restrictions for token packages.

#### Related ADRs

None
<!-- markdownlint-enable MD001 -->

## Context

The service parses and verifies each request’s token before policy evaluation. The planned `tokencheck` command
will reuse token verification to check tokens offline.

### Goals

- **G1**. Let `tokencheck` build without the HTTP server.

## Decision

We will keep imports of the service’s HTTP packages and Go’s `net/http` out of token packages.

### Terms

- **Token package**: a Go package in `internal/token/` or any of its subdirectories.
- **HTTP package**: a Go package in `internal/http/` or any of its subdirectories.

### Rules

#### Imports in token packages

- **R1** (`token`). No token package may import an HTTP package.
- **R2** (`token`). No token package may import `net/http`.

### Confirmation

- **R1**: the depguard rule `token-no-http` in [`.golangci.yml`](../../.golangci.yml) flags imports of HTTP packages
  in token packages. [CI](../../.github/workflows/ci.yml) runs golangci-lint on every pull request.
- **R2**: the same depguard rule flags imports of `net/http` in token packages.

### Justification

Importing an HTTP package would pull service code into the build of `tokencheck` (R1, G1). A direct import of
`net/http` would also bring Go’s HTTP server into the build (R2, G1).
````

### File: docs/adr/README.md

````markdown
# Architecture decision records

## Code layers

| Layer | Paths |
| --- | --- |
| `token` | `internal/token/` |
| `http` | `internal/http/` |
| `service entry point` | `cmd/token-gate/` |

Each directory includes its subdirectories and the tests beside the code. The following paths belong to no layer
while no rule constrains them.

- `docs/adr/`
- `AGENTS.md`
- `go.mod` and `go.sum`
- `.golangci.yml`
- `.github/workflows/ci.yml`

When you add a file outside these paths, extend the layer map or the list of paths that belong to no layer.
Map any file that a rule constrains to a layer.

## Which rules apply

`Accepted` records bind a change. `Proposed`, `Rejected`, and `Superseded` records do not.

Before changing code, read **Related ADRs**, **Terms**, **Rules**, **Confirmation**, and **Implementation notes**
in the records that govern it. If a record’s **Related ADRs** names one of its rules as replaced, apply the
replacement rule instead. An exception that points to another rule applies only while that rule binds the change.

You decide anything the rules leave open.

## How to cite a rule

In code comments, documentation, and change descriptions, write the record number and the number of the rule or
other numbered element together, as in `ADR-0012 R1` or `ADR-0012 G1`. Keep each address on one line.

Give each rule its full address, as in `ADR-0012 R1` and `ADR-0012 R2`. List rules individually without ranges.

## Commit and pull request trailers

End each commit message and pull request description for a change to governed code with the applicable
`Implements:` and `Defers:` trailers. For a pull request with several commits, describe each commit’s part in
its own trailers and the whole change in the pull request description.

- Use `Implements:` for rules the change meets in every case.
- Use `Defers:` for rules the change leaves wholly or partly for later. Name the existing issue or pull request
  that will cover the remaining cases.
- If no issue or pull request exists, ask the user to open an issue. Until then, omit the rule from the trailers
  and identify the gap in the pull request description. Use only real issue or pull request numbers.
- If the change implements no rule and defers none, omit both trailers.

For example, if a change implements `ADR-0012 R1` and an existing issue #208 covers the rest of `ADR-0012 R2`,
the trailers look like this.

```text
Implements: ADR-0012 R1
Defers: ADR-0012 R2 to #208
```

## Checking a change

Follow [Checking a change](<adr-authoring-skill-url>#checking-a-change) in the `adr-authoring` skill.
````

### File: AGENTS.md

````markdown
# Agent instructions

- Run `go test ./...` and `golangci-lint run` before you commit.
- Write commit messages in Conventional Commits.

The architecture decision records govern code under the paths in the [ADR reading guide](docs/adr/README.md).
Read the guide before changing that code. End the commit message and pull request description with the
`Implements:` and `Defers:` trailers as the guide directs.
````

### Message to the user

I marked ADR-0012 `Accepted` based on @example-architect’s approval. What date did the team accept the decision?

The guide’s `Checking a change` link needs a permanent target before merge. Which GitHub URL and version should it use for the `adr-authoring` skill?

I used the guide’s exception for changes that implement and defer no rules. Did the team intend to require both trailers even for those changes? If so, what should an empty trailer contain?

## Request 2

### File: docs/adr/0013-refuse-tokens-with-algorithm-none.md

````markdown
# Refuse tokens whose header names the algorithm `none`

## Status

Accepted

<!-- markdownlint-disable MD001 -->
#### Owner

@example-security-architect

#### Participants and approvers

Security architect @example-security-architect approved the refusal of tokens that name `none`.

#### Related ADRs

None
<!-- markdownlint-enable MD001 -->

## Context

The service checks each request’s token before policy evaluation. A token that names `none` as its algorithm
provides no signature for the verifier to check.

## Decision

We will refuse tokens whose header names `none` and report the reason to the HTTP client.

### Rules

#### Token verification

- **R1** (`token`, `http`). When a request’s token header names `none` as the algorithm, `internal/token/verify`
  must refuse the token. The HTTP server must respond to that request with HTTP 401 and the reason code
  `TOKEN_ALG_NONE`.
````

### Message to the user

I marked ADR-0013 `Accepted` based on @example-security-architect’s approval. What date did the team accept the decision?

I grouped verification and the HTTP response into one rule, ADR-0013 R1. No test covers it yet. When a test covers the refusal, status, and reason code, add it under `Confirmation`.
