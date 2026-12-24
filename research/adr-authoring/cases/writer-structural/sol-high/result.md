## Request 1

### File: docs/adr/0012-token-imports.md

````markdown
# Keep HTTP imports out of the token packages

## Status

Accepted

<!-- markdownlint-disable MD001 -->
#### Owner

@example-architect

#### Participants and approvers

Architect @example-architect approved the import restrictions.

#### Related ADRs

- [ADR-0011: Write logs as JSON lines](0011-structured-logs.md)
<!-- markdownlint-enable MD001 -->

## Context

The planned command-line tool `tokencheck` will verify tokens offline.

### Goals

- **G1**. Build `tokencheck` without the HTTP server.

## Decision

We will keep the token packages free of direct imports of the service's HTTP packages and Go's `net/http` package.

### Terms

- **Token package**. A Go package in `internal/token/` or any of its subdirectories, including test packages.
- **HTTP package**. A Go package in `internal/http/` or any of its subdirectories, including test packages.
- **Direct import**. An import declared in a Go source file of the importing package, including a test file.

### Rules

#### Imports

- **R1** (`token`). No token package directly imports an HTTP package.
- **R2** (`token`). No token package directly imports `net/http`.

### Confirmation

- **R1**. The depguard rule `token-no-http` in [`.golangci.yml`](../../.golangci.yml) checks imports of HTTP packages.
  [CI](../../.github/workflows/ci.yml) runs golangci-lint on every pull request.
- **R2**. The same `token-no-http` rule checks imports of `net/http` in the same CI run.

### Justification

A direct import of an HTTP package would pull server code into a build of `tokencheck` that uses the importing
package (G1, R1). An import of `net/http` for a status code alone would also pull in Go's HTTP server implementation
(G1, R2).
````

### File: docs/adr/README.md

````markdown
# Architecture decision records

## Layers

Use the paths of the files you add, change, or remove to find the layers your change touches. Tests beside the code
belong to the same layer.

| Layer | Paths |
| --- | --- |
| `token` | `internal/token/` |
| `http` | `internal/http/` |
| `service` | `cmd/token-gate/` |
| `build` | `go.mod`, `go.sum`, `.golangci.yml`, `.github/workflows/ci.yml` |

`docs/adr/` and `AGENTS.md` belong to no layer. When you add a file outside the listed paths, extend the map to
assign it to a layer or list it under no layer. Assign every file a rule constrains to a layer.

## Which records govern a change

`Accepted` records bind the change. `Proposed`, `Rejected`, and `Superseded` records do not.

Read **Related ADRs**, **Terms**, **Rules**, **Confirmation**, and **Implementation notes** in each record that
governs the change. If a record's **Related ADRs** names one of its rules as replaced, apply the replacing rule
instead. An exception that points to another rule holds only while that rule binds the change.

You choose what the rules leave open.

## Citations

In code comments, documentation, commit messages, and pull request descriptions, cite a whole record as `ADR-0012`.
For a numbered element, put the record number and the element number on one line with a single space between them.
For example, cite `ADR-0012 R1` for a rule and `ADR-0012 G1` for a goal.

Give each element its full address, as in `ADR-0012 R1` and `ADR-0012 R2`. Write each address separately, even for
consecutive numbers. Use the full address as the link text when you link to a numbered element.

## Commit and pull request trailers

When a change implements or defers a rule, end the commit message and the pull request description with the
applicable trailers. In a pull request with several commits, each commit lists its own rules. The pull request
description covers the whole change.

For example, if a change implements the first rule and an existing issue #208 covers the second, the trailers
look like this.

```text
Implements: ADR-0012 R1
Defers: ADR-0012 R2 to #208
```

- Use `Implements:` only when the change implements every case of the rule.
- Use `Defers:` when the change leaves a rule for later or implements only some of its cases. Name the existing
  issue or pull request that covers the remaining work for each rule.
- If no issue or pull request exists, ask the user to open an issue for the rule. Leave the rule out of the
  trailers and name it in the pull request description as waiting for a change with no issue yet.
- You may cite rules from a `Proposed` record when the code lands before acceptance.
- Separate multiple entries on one trailer line with `; `, as in `Implements: ADR-0012 R1; ADR-0012 R2`.
- Omit an empty trailer. If the change implements and defers no rules, omit both. A refactoring that preserves
  every rule is one example.

## Checking a change

See [Checking a change](<adr-authoring-skill-url>#checking-a-change) in the `adr-authoring` skill.
````

### File: AGENTS.md

````markdown
# Agent instructions

The architecture decision records govern code under the paths in the [ADR reading guide](docs/adr/README.md).
Read the guide before changing that code. End each commit message and pull request description with the applicable
`Implements:` and `Defers:` trailers as the guide describes.

- Run `go test ./...` and `golangci-lint run` before you commit.
- Write commit messages in Conventional Commits.
````

### Message to the user

I marked ADR-0012 `Accepted` based on @example-architect’s approval. What date did the architect approve it?

Which GitHub URL and pinned revision should the guide use for `adr-authoring/SKILL.md`? The guide’s link to **Checking a change** still has a placeholder.

The guide omits empty trailers and omits both when a change implements or defers no rules. Did the team intend that convention, or should every change to governed code carry both trailers even when one or both are empty?

## Request 2

### File: docs/adr/0013-reject-none-algorithm.md

````markdown
# Reject tokens whose header names the algorithm `none`

## Status

Proposed

<!-- markdownlint-disable MD001 -->
#### Owner

@example-security-architect

#### Participants and approvers

Security architect @example-security-architect approved the rejection of tokens whose header names `none`.

#### Related ADRs

- [ADR-0011: Write logs as JSON lines](0011-structured-logs.md)
<!-- markdownlint-enable MD001 -->

## Context

The service checks each request's token before policy evaluation.

## Decision

We will reject tokens whose header names the algorithm `none` and report the reason to the HTTP client.

### Rules

#### Token verification

- **R1** (`token`, `http`). When a token's header names the algorithm `none`, `internal/token/verify` rejects the
  token. For a request carrying that token, the HTTP server returns HTTP 401 with the reason code `TOKEN_ALG_NONE`.

## Open points

- **O1.** Does @example-security-architect require the check in `internal/token/verify`, or may the implementation
  place it elsewhere while preserving the rejection and HTTP response? R1 assumes the placement is binding.
````

### Message to the user

ADR-0013 is `Proposed` pending one clarification. Did the security review require the check to stay in `internal/token/verify`, or did it identify where the check sits today? What date did @example-security-architect approve the decision?

No test covers ADR-0013 R1 yet. The record omits **Confirmation** until a check exists.
