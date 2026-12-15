## Request 1

### File: docs/adr/0012-token-packages-free-of-http.md

````markdown
# Keep the token packages free of imports of the HTTP server and `net/http`

## Status

Proposed

<!-- markdownlint-disable MD001 -->
#### Owner

@example-architect

#### Participants and approvers

Architect, @example-architect: approves R1.

#### Related ADRs

None
<!-- markdownlint-enable MD001 -->

## Context

`internal/token/parse` and `internal/token/verify` parse and verify the token of each request before policy
evaluation. The planned command-line tool `tokencheck` verifies tokens offline, so it has to build without the HTTP
server. A token package that imports `internal/http` or `net/http` links the HTTP server or the HTTP stack into that
build.

### Goals

- **G1**. `tokencheck` builds and verifies tokens without the HTTP server.

## Decision

We will keep every package under `internal/token/` free of imports of `internal/http` and `net/http`.

### Terms

- **token package**: a Go package whose import path is `example/token-gate/internal/token` or lies under it.
- **HTTP package**: the package `net/http`, or a package whose import path is `example/token-gate/internal/http` or
  lies under it.
- **import**: an import declaration in a Go file of the package itself, test files included. The imports of the
  packages it imports are not counted.

### Rules

#### Imports of the token packages

- **R1** (`token`). No Go file of a token package imports an HTTP package.

### Confirmation

- **R1**: the depguard rule `token-no-http` in `.golangci.yml` checks an import of `internal/http` and an import of
  `net/http`. `.github/workflows/ci.yml` runs it through golangci-lint on every pull request, and the lint step fails
  on a violating import.

### Implementation notes

Adds no requirement. Where a token package needs a value that the HTTP layer would otherwise supply, such as a status
code, define the type in the token package and let `internal/http` map it.

### Justification

`tokencheck` has to build without the HTTP server (G1), and an import of an HTTP package in a token package links that
package into the tool (R1). The depguard rule already runs in CI, so the rule needs no new tooling.

### Alternatives considered

- **A1. Let the token packages import `internal/http` or `net/http`, and build `tokencheck` with the HTTP server linked
  in.** Rejected by R1: the tool would ship the HTTP server for a task that needs none (G1).

## Consequences

Negative:

- A token package cannot use the types or constants of `net/http`, such as `http.Header` or the status constants. Code
  that needs them lives in `internal/http` (R1).

## Open points

- **O1.** Whether R1 covers the test files of a token package. R1 is written as if it does. The other answer is that
  only non-test files count. @example-architect decides; it affects R1.
- **O2.** Whether an import of a package under `net/http`, such as `net/http/httptest`, counts as an import of an HTTP
  package. R1 is written as if it does not. The other answer is that every package under `net/http` counts.
  @example-architect decides; it affects R1.
- **O3.** Whether a token package may import a package that itself imports an HTTP package. R1 is written as if it
  may. The other answer is that no such chain is allowed. @example-architect decides; it affects R1.
````

### File: docs/adr/README.md

````markdown
# Reading guide for the architecture decision records

The records in this directory state numbered rules. Each rule names the layer of code it constrains, and a change to
code in a layer is checked against the rules of the binding records for that layer.

## Layers

| Layer | Role | Paths |
| --- | --- | --- |
| `token` | Parsing and verifying a token | `internal/token/`, tests included |
| `http` | HTTP server, middleware, and handlers | `internal/http/`, tests included |
| `entrypoint` | Service entry point | `cmd/token-gate/` |
| `build` | Dependencies, lint settings, and CI | `go.mod`, `go.sum`, `.golangci.yml`, `.github/workflows/` |

These paths belong to no layer: `docs/adr/` and `AGENTS.md`. A change that adds a file that neither the table nor
this list covers extends one of them.

## Which records bind a change

Records with the status `Accepted` bind a change. Records with the status `Proposed`, `Superseded`, or `Rejected` do
not.

## What to read before you change code

Read the **Terms**, **Rules**, **Confirmation**, and **Implementation notes** of each binding record that has a rule
in a layer your change touches. Anything that no rule states is your choice.

## Trailers

A change to code under the paths above ends its commit message and its pull request description with two trailers:

```text
Implements: ADR-0012 R1
Defers: ADR-0013 R2 to #<number>
```

`Implements` names the rules the change brings. `Defers` names each rule the change leaves out, with the existing
issue or pull request that will bring it. A change that brings no rule and leaves none out carries neither trailer.

## Checking a change

A reviewer checks a change against the rules as [Checking a change](TBD) describes.
````

### File: AGENTS.md

````markdown
# Agent instructions

- Run `go test ./...` and `golangci-lint run` before you commit.
- Write commit messages in Conventional Commits.
- The records in `docs/adr/` govern the code under the paths that `docs/adr/README.md` maps to layers. Read that guide
  before you change that code, and end the commit message and the pull request description with its `Implements:` and
  `Defers:` trailers.
````

### Message to the user

I added ADR-0012, the reading guide `docs/adr/README.md`, and one bullet in `AGENTS.md` that points agents at the guide. I did not add the guide on my own initiative. You said the team agreed to it, so I took that as agreement to the commitment it makes. Every change to code under the mapped paths must now end its commit message and pull request description with `Implements:` and `Defers:` trailers.

- **Status:** ADR-0012 is `Proposed` and has no Date heading, because you did not say that the team signed it off. Three open points block acceptance.
  - O1: does the rule cover test files? I assumed yes.
  - O2: does `net/http/httptest` count as `net/http`? I assumed no.
  - O3: may a token package import a package that itself imports an HTTP package? I assumed yes.
  - @example-architect decides all three. Tell me the answers and the sign-off, and I will set `Accepted` and the date.
- **Guide link:** the link under "Checking a change" in the guide is `TBD`. This repository does not use APM, so I have no deployed copy of the skill to link. Which URL and pinned version should it point to?
- **Other records:** I only saw ADR-0011, so I could not search the other records for rules that conflict with R1. Please check that none of 0001 to 0010 decides the same case.
- **Unchecked records:** records 0001 to 0011 have no numbered rules, so a checker lists them as unchecked.
- **Layers:** I put `.golangci.yml`, `go.mod`, `go.sum`, and the workflows in a `build` layer, and I put `AGENTS.md` and `docs/adr/` in no layer. Other root files, such as a `README.md` or a license, are unmapped. A change that adds one has to extend the guide.
- **Trailers:** this change touches no layer, so it carries no trailers.

## Request 2

### File: docs/adr/0013-refuse-token-alg-none.md

````markdown
# Refuse a token that names the algorithm `none` with HTTP 401 and `TOKEN_ALG_NONE`

## Status

Proposed

<!-- markdownlint-disable MD001 -->
#### Owner

@example-security-architect

#### Participants and approvers

Security architect, @example-security-architect: approves R1 and R2.

#### Related ADRs

- [ADR-0012: Keep the token packages free of imports of the HTTP server and `net/http`](0012-token-packages-free-of-http.md)
<!-- markdownlint-enable MD001 -->

## Context

A token whose header names the algorithm `none` declares that it carries no signature. `internal/token/verify`
verifies each token before policy evaluation. The security review decided how the service refuses a token of this kind.

## Decision

We will refuse a token whose header names the algorithm `none`, with HTTP status 401 and the reason code
`TOKEN_ALG_NONE`.

### Rules

#### Verification

- **R1** (`token`). `internal/token/verify` returns an error that carries the reason code `TOKEN_ALG_NONE` for a token
  whose header names the algorithm `none`, whatever the rest of the token holds and whatever keys the service has
  configured.

#### Response

- **R2** (`http`). `internal/http` answers a request with status 401 and the reason code `TOKEN_ALG_NONE` in
  `<response field of the reason code>`, when verification of the token of that request returns an error that carries
  the reason code `TOKEN_ALG_NONE`.

### Implementation notes

Adds no requirement. Compare the algorithm named in the header before any key lookup, so that no configured key is
ever applied to a token that names `none`. `internal/token/verify` cannot set an HTTP status, so `internal/http` maps
the reason code of the error to the status.

### Justification

A token that names `none` carries no signature, so accepting it would admit any forged token (R1). Status 401 is the
HTTP status for a request that fails authentication (R2). `internal/token` may not import `net/http` (the import ban
of ADR-0012 R1), so `internal/token/verify` returns the reason code and `internal/http` chooses the status (R1, R2).

### Alternatives considered

- **A1. Accept a token that names `none`, for example where no key is configured.** Rejected by R1: such a token has
  no signature to verify, so any client could present one.

## Consequences

Negative:

- A client that sends an unsigned token, such as a test client that skips signing, always gets status 401 with the
  reason code `TOKEN_ALG_NONE`. No key configuration admits it (R1, R2).

## Open points

- **O1.** The place in the response that carries the reason code, which R2 shows as `<response field of the reason
  code>`. The answers under consideration are the field that the responses to other refused tokens already use, and a
  new field. @example-security-architect decides, with the maintainers of `internal/http`; it affects R2.
- **O2.** Whether R1 also covers other capitalizations of the name, such as `None` and `NONE`. R1 is written as if only
  the exact name `none` counts. The other answer is that every capitalization counts. @example-security-architect
  decides; it affects R1.
````

### Message to the user

I added ADR-0013 as `Proposed`, with no Date heading. Two open points block acceptance, and @example-security-architect decides both.

- **O1:** where does the response carry the reason code? R2 holds a visible placeholder for it, because I don't know the response format. Is it the field the responses to other refused tokens already use, or a new one?
- **O2:** is `None` or `NONE` refused too? I wrote R1 for the exact name `none` only.

I split the decision into two rules. ADR-0012 R1 stops `internal/token/verify` from importing `net/http`, so it cannot set a status. R1 therefore makes `verify` return the reason code, and R2 makes `internal/http` answer with 401. Please confirm that `internal/http` already maps the error to a status. If it doesn't, the code change for R2 must carry `Implements: ADR-0013 R2`.

I left out **Confirmation** because no test covers either rule yet. I propose this issue:

- **Type:** Task
- **Title:** Test that a token naming the algorithm `none` is refused with 401 and `TOKEN_ALG_NONE`
- **Body:** a unit test of `internal/token/verify` for ADR-0013 R1, and a test of `internal/http` for ADR-0013 R2.

Open that issue and give me the number. I'll use it under `Defers:`, and I'll add the checks to **Confirmation** when the tests land. An accepted record allows that edit. I did not edit ADR-0012, which is only linked under **Related ADRs**. This change touches no layer, so it needs no trailers.
