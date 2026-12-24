## Request 1

### File: docs/adr/0012-keep-http-out-of-token-packages.md

````markdown
# Keep HTTP imports out of the token packages

## Status

Accepted

<!-- markdownlint-disable MD001 -->
#### Owner

@example-architect

#### Participants and approvers

@example-architect, architect, approved the import restrictions at the architecture meeting.
<!-- markdownlint-enable MD001 -->

## Context

The planned `tokencheck` command will use the service's token packages to verify tokens offline.

### Goals

- **G1**. Build `tokencheck` without the HTTP server.

## Decision

We will keep the token packages independent of the service's HTTP packages and Go's `net/http` package.

### Terms

- **Token package**. A Go package in `internal/token/` or any of its subdirectories.
- **Service HTTP package**. A Go package in `internal/http/` or any of its subdirectories.
- **Import**. A direct import declared in a Go source file, including a test file.

### Rules

#### Imports in token packages

- **R1** (`token`). No token package imports a service HTTP package.
- **R2** (`token`). No token package imports `net/http`.

### Confirmation

The workflow in [`.github/workflows/ci.yml`](../../.github/workflows/ci.yml) runs `golangci-lint` on every pull request.
The `depguard` rule `token-no-http` in [`.golangci.yml`](../../.golangci.yml) checks both restrictions.

- **R1**. `token-no-http` flags imports of service HTTP packages in token packages.
- **R2**. `token-no-http` flags imports of `net/http` in token packages.

### Justification

A direct import of a service HTTP package would make the build of `tokencheck` depend on that package (G1, R1).
Go's `net/http` also provides an HTTP server, so the restriction covers that package even when the code uses
only its status constants (G1, R2).
````

### File: docs/adr/README.md

````markdown
# Architecture decision records

Read the records for each layer you change. Only records with status `Accepted` bind the change.
Records with status `Proposed`, `Superseded`, or `Rejected` do not bind it.

## Layers

| Layer | Role | Paths |
| --- | --- | --- |
| `token` | Parse and verify tokens | `internal/token/` |
| `http` | Serve HTTP requests | `internal/http/` |
| `service` | Start the service | `cmd/token-gate/` |
| `build` | Manage Go dependencies and run CI checks | `go.mod`, `go.sum`, `.golangci.yml`, `.github/workflows/ci.yml` |

Each directory includes its subdirectories and the tests beside the code. `docs/adr/` and `AGENTS.md` belong
to no layer. If you add a path this table and list leave out, extend the map in the same change.

## Writing code

Read **Terms**, **Rules**, **Confirmation**, and **Implementation notes** in the records that govern your
change. You choose how to handle anything the rules leave open.

In code comments, documentation, and change descriptions, cite each numbered item by its full address.
Keep the address on one line, with one space between the record and the item. Write `ADR-0012 R1` for a rule
or `ADR-0012 G1` for a goal. For several rules, write `ADR-0012 R1` and `ADR-0012 R2`. Give each rule its
own address and avoid ranges.

## Commit and pull request trailers

For changes to governed code, put the applicable trailers at the end of each commit message and the pull
request description. Each commit covers its own changes. The pull request description covers the whole change.

- `Implements:` names each rule the change implements in full.
- `Defers:` names each rule the change leaves wholly or partly unmet and the existing issue or pull request
  that will complete it.

Separate entries with semicolons. For example, if issue `#208` tracks the remaining work, the trailers
could read as follows.

```text
Implements: ADR-0012 R1
Defers: ADR-0012 R2 to #208
```

If a deferred rule has no issue or pull request yet, name it in the description and leave it out of the
trailers. If the change implements no rule and defers none, omit both trailers.

## Checking a change

Follow **Checking a change** in the `adr-authoring` skill.
````

### File: AGENTS.md

````markdown
# Agent instructions

- Run `go test ./...` and `golangci-lint run` before you commit.
- Write commit messages in Conventional Commits.

The architecture decision records govern code under the paths mapped in the [ADR reading guide](docs/adr/README.md).
Read the guide before changing that code. End each commit message and the pull request description with the
applicable `Implements:` and `Defers:` trailers as the guide directs.
````

### Message to the user

I marked ADR-0012 as `Accepted` based on the architect’s approval. What date did the team accept it?

The reading guide names **Checking a change** in plain text. Where should it link to the `adr-authoring` skill? Please provide the repository path or the GitHub URL for the version the team uses.

The guide follows the skill’s trailer rules. A change that implements or defers no rules carries neither trailer. Should both trailers appear on every governed code change, even when one or both would be empty?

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

@example-security-architect, security architect, approved the refusal at the security review.
<!-- markdownlint-enable MD001 -->

## Context

The service checks each request's token before policy evaluation. The algorithm `none` provides no signature
for the verifier to check.

## Decision

We will refuse tokens whose header names the algorithm `none` and report the reason to the HTTP caller.

### Rules

#### Token verification and the HTTP response

- **R1** (`token`, `http`). When a request's token header names the algorithm `none`, the verifier refuses
  the token and the HTTP server returns status `401` with reason code `TOKEN_ALG_NONE`.

### Implementation notes

Adds no requirement. For R1, use `internal/token/verify` to check the algorithm and return a failure that
identifies the reason. Map that failure to the HTTP response in `internal/http/`.
````

### Message to the user

I marked ADR-0013 as `Accepted` based on the security architect’s approval. What date did the team accept it?

ADR-0013 R1 has no test coverage yet. I left out **Confirmation** until a check exists. The rule covers both verification and the HTTP response, so a test of the verifier alone would leave the status and reason code unchecked.
