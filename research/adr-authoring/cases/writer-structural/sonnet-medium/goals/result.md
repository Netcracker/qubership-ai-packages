## Request 1

### File: docs/adr/0012-token-packages-free-of-http.md

````markdown
# Keep the `internal/token` packages free of imports of `internal/http` and `net/http`

## Status

Proposed

<!-- markdownlint-disable MD001 -->
#### Owner

@example-architect

#### Participants and approvers

- Architect, @example-architect: approves R1 and R2.

#### Related ADRs

None
<!-- markdownlint-enable MD001 -->

## Context

The service checks the token of each request before policy evaluation. The packages `internal/token/parse` and
`internal/token/verify` parse and verify the token. The planned command-line tool `tokencheck` will verify tokens
offline, and it has to build without the HTTP server.

### Goals

- **G1**. `tokencheck` builds without the HTTP server.

## Decision

We will keep every package under `internal/token/` free of imports of packages under `internal/http/` and of the
package `net/http`.

### Terms

- **token package**: a Go package in the directory `internal/token/` or in a directory below it, at any depth.
- **HTTP server package**: a Go package in the directory `internal/http/` or in a directory below it, at any depth.
- **import**: an import declaration in any Go source file of the package, test files included (O1).

### Rules

#### Imports of the token packages

- **R1** (`token`). No token package imports an HTTP server package.
- **R2** (`token`). No token package imports the package `net/http`.

### Confirmation

- **R1**: the depguard rule `token-no-http` in `.golangci.yml` reports an import of an HTTP server package from a token
  package. CI runs it through golangci-lint on every pull request.
- **R2**: the same depguard rule reports an import of `net/http` from a token package.

### Implementation notes

Adds no requirement. Where a token package needs data that arrives over HTTP, such as a header value, let
`internal/http` extract it and pass it in as a string or as a type that the token package defines.

### Justification

`tokencheck` has to build without the HTTP server (G1). R1 keeps the server code out of the packages that `tokencheck`
builds from. R2 keeps out the standard library package that provides the Go HTTP server.

### Alternatives considered

- **A1. Let a token package import `internal/http` for its request or response types.** Rejected by R1: `tokencheck`
  would then build the HTTP server (G1).
- **A2. Forbid only imports of `internal/http` and let a token package import `net/http`.** Rejected by R2: `tokencheck`
  would then link the standard library HTTP server (G1).

## Consequences

Negative:

- A token package cannot use the HTTP client or the types of `net/http`, such as `http.Header` (R2).

## Open points

- **O1.** Do test files count as import sites for R1 and R2? Answers under consideration: yes, as the Terms assume, or
  only the Go files that a build of `tokencheck` compiles. @example-architect decides. The settings of `token-no-http`
  must then match the answer.
- **O2.** Does R2 reach packages below `net/http`, such as `net/http/httptest`? Answers under consideration: only the
  package `net/http`, as R2 assumes, or `net/http` and every package below it. @example-architect decides.
````

### File: docs/adr/README.md

````markdown
# Architecture decision records

Each record in this directory states a decision as numbered rules. ADR-0001 to ADR-0011 have no numbered rules, so a
check of a change reports them as unchecked.

## Layers

A layer names the code that a rule constrains. A test beside its code belongs to the layer of that code.

| Layer | Role | Paths |
| --- | --- | --- |
| `token` | Parse and verify a token | `internal/token/` |
| `http` | HTTP server, middleware, and handlers | `internal/http/` |
| `entry` | Entry point of the service | `cmd/token-gate/` |

These paths belong to no layer, because no rule constrains them: `docs/adr/`, `AGENTS.md`, `.github/`,
`.golangci.yml`, `go.mod`, and `go.sum`. A rule that constrains one of them gives it a layer. A change that adds a file
that neither the table nor this list covers, such as the code of `tokencheck`, extends one of them.

## Which records bind a change

A record with the status `Accepted` binds every change. A record with the status `Proposed`, `Superseded`, or
`Rejected` binds none.

## What to read when you change code

Read the **Terms**, **Rules**, **Confirmation**, and **Implementation notes** of each binding record that governs the
layer you change. Where no rule states a requirement, the choice is yours.

## Trailers

Every change to code in a layer ends its commit message and its pull request description with two trailers:

```text
Implements: ADR-0012 R1, R2
Defers: ADR-0012 R2 to #<issue or pull request>
```

- `Implements` lists each rule that the change brings, in every case the rule describes.
- `Defers` lists each rule that the change leaves out, with the existing issue or pull request that will bring it.

A change that brings no rule and leaves none out carries neither trailer. In a pull request with several commits, each
commit carries the trailers of its own part, and the description carries them for the whole change.

## Checking a change

The procedure is in <link to "Checking a change" in the adr-authoring skill, at the version this repository pins>.
````

### File: AGENTS.md

````markdown
# Agent instructions

- Run `go test ./...` and `golangci-lint run` before you commit.
- Write commit messages in Conventional Commits.
- The records in `docs/adr/` govern the code under the paths that `docs/adr/README.md` maps to layers. Read that guide
  before you change such code, and end the commit message and the pull request description with the `Implements:` and
  `Defers:` trailers that it describes.
````

### Message to the user

I wrote ADR-0012 with status `Proposed`. The meeting notes don't say it is accepted, and it has two open points. On acceptance, set `Accepted`, add the `#### Date` heading, and clear the open points.

Questions for you:

1. **O1:** Do test files count for R1 and R2? I assumed they do. If you disagree, the settings of `token-no-http` must match your answer.
2. **O2:** Does R2 also cover `net/http/httptest` and the other packages below `net/http`? I assumed it covers only `net/http`.
3. **Guide link:** What is the URL and pinned version of the `adr-authoring` skill's "Checking a change" section? The repository doesn't use APM, so the README has a visible placeholder for the link, and I did not guess one.

What I wrote and assumed:

- **Guide and trailers:** The team agreed to the guide and the trailers, so I added `docs/adr/README.md` and a bullet in `AGENTS.md`. The guide commits every change to code under `internal/token/`, `internal/http/`, or `cmd/token-gate/` to the `Implements:` and `Defers:` trailers. `Defers` needs an existing issue or pull request.
- **No trailers on this change:** It touches only `docs/adr/` and `AGENTS.md`, which belong to no layer, so it carries neither trailer.
- **Layers:** I mapped three layers from the repository facts. I left `.golangci.yml`, `go.mod`, `go.sum`, and `.github/` outside any layer, because no rule constrains them. The code of `tokencheck` will extend the layer list when it lands.
- **Unchecked records:** ADR-0001 to ADR-0011 have no numbered rules, so a check of a change reports them as unchecked.
- **R1 and R2:** I split the two bans into two rules so a change can claim each separately.
- **Alternatives:** A1 and A2 are not from the meeting. I derived them from the rules, so please confirm or replace them.

## Request 2

### File: docs/adr/0013-refuse-none-algorithm-tokens.md

````markdown
# Refuse a token whose header names the algorithm `none` with HTTP 401 and `TOKEN_ALG_NONE`

## Status

Proposed

<!-- markdownlint-disable MD001 -->
#### Owner

@example-security-architect

#### Participants and approvers

- Security architect, @example-security-architect: approves R1 and R2.

#### Related ADRs

- [ADR-0012: Keep the `internal/token` packages free of imports of `internal/http` and `net/http`](0012-token-packages-free-of-http.md)
<!-- markdownlint-enable MD001 -->

## Context

The security review of the token check found that a token can name the algorithm `none` in its header. The service
checks the token of each request before policy evaluation, and `internal/token/verify` verifies it.

## Decision

We will refuse every token whose header names the algorithm `none`, with HTTP status 401 and the reason code
`TOKEN_ALG_NONE`. `internal/token/verify` makes the check.

### Terms

- **none token**: a token whose header names the algorithm `none`, where the name is compared without regard to ASCII
  letter case (O2).
- **reason code**: the identifier that names why a token was refused.

### Rules

#### Refusal of a none token

- **R1** (`token`). `internal/token/verify` refuses a none token, and the reason code of the refusal is
  `TOKEN_ALG_NONE`.
- **R2** (`http`). A request whose token `internal/token/verify` refuses with the reason code `TOKEN_ALG_NONE` receives
  HTTP status 401, and its response carries that reason code in `<response field for reason codes>` (O1).

### Implementation notes

Adds no requirement. The ban on `net/http` imports in the token packages (ADR-0012 R2) keeps `internal/token/verify`
from setting a status. Let it return an error that carries the reason code, and let `internal/http` map that error to
the status 401.

### Justification

A token that names `none` declares that it carries no signature, so a check that accepted it would let a request pass
with a token anyone can write (R1). The status 401 tells the client that authentication failed, and the reason code
lets the client and the operator tell this refusal from other ones (R2).

### Alternatives considered

- **A1. Treat a none token like any token with an invalid signature, and refuse it with the reason code of that
  failure.** Rejected by R1 and R2: the response would not show that the token named `none`.

## Consequences

Negative:

- No setting lets the service accept a none token, so any test fixture that uses one is refused (R1).

## Open points

- **O1.** Which field of the response carries the reason code? The answer is the field that the other reason codes of
  the service already use, or a new one. @example-security-architect decides. It affects R2.
- **O2.** Is the algorithm name compared without regard to ASCII letter case, so that `None` and `NONE` also count? The
  Terms assume yes. The other answer is an exact match of `none`. @example-security-architect decides. It affects R1 and
  R2.
````

### Message to the user

I wrote ADR-0013 with status `Proposed`, and it has two open points that block acceptance.

Questions for you:

1. **O1:** Which response field carries the reason code? You didn't say, so R2 has a visible placeholder.
2. **O2:** Is `none` matched without regard to letter case? I assumed it is, so `None` and `NONE` are refused too. If the security review wants an exact match, the Terms change.

What I wrote and assumed:

- **R1 and R2:** I split the requirement into two rules, because the check sits in `internal/token/verify` and the 401 belongs to `internal/http`. ADR-0012 R2 bars `net/http` from the token packages, so a single rule saying that `verify` responds with 401 would conflict with it. The Implementation notes say how to meet both.
- **Justification and A1:** The reasons in the Justification and the alternative A1 are mine, not from the review notes. Please confirm or replace them.
- **Confirmation:** No test covers R1 or R2 yet, so the record has no **Confirmation** section. I suggest two tests. One in `internal/token/verify` should check that a token with `alg` set to `none` is refused with `TOKEN_ALG_NONE`. One in `internal/http` should check that such a request receives 401 with the reason code. When they land, add the entries to **Confirmation**. An accepted record allows that edit.
- **Trailers:** The code change that adds the tests, or the mapping if it is missing, ends its commit message and pull request description with `Implements: ADR-0013 R1, R2`. Trailers may name a rule of a `Proposed` record.
- **Layers:** This change touches only `docs/adr/`, which belongs to no layer, so it carries no trailers. The reading guide needs no edit.
