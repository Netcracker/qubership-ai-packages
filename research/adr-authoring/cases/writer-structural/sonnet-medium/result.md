## Request 1

### File: docs/adr/0012-token-packages-free-of-http-imports.md

````markdown
# Keep packages under `internal/token/` free of imports of `internal/http/` and `net/http`

## Status

Proposed

<!-- markdownlint-disable MD001 -->
#### Owner

@example-architect

#### Participants and approvers

Architect, @example-architect: approves the record.

#### Related ADRs

None
<!-- markdownlint-enable MD001 -->

## Context

The service checks the token of each request before policy evaluation. The packages that parse and verify a token are
`internal/token/parse` and `internal/token/verify`. The HTTP server, its middleware, and its handlers are in
`internal/http/`.

The team plans a command-line tool, `tokencheck`, that verifies tokens offline. It has to build without the HTTP server.

### Goals

- **G1**. Build `tokencheck` without the HTTP server.

## Decision

We will keep every package under `internal/token/` free of imports of `internal/http/` and of `net/http`.

### Terms

- **token package**: a Go package in `internal/token/` or in a directory below it, such as `internal/token/parse` and
  `internal/token/verify`.
- **HTTP package**: `net/http`, or a package of this module in `internal/http/` or in a directory below it.
- **imports**: a package imports another when a Go file of the package, a test file included, lists the other in an
  import declaration. A package that an imported package imports does not count.

### Rules

#### Imports of the token packages

- **R1** (`token`). No token package imports an HTTP package.

### Confirmation

- **R1**: the depguard rule `token-no-http` in `.golangci.yml`, which golangci-lint runs in CI on every pull request,
  fails on a token package that imports `internal/http/` or `net/http`.

### Implementation notes

Adds no requirement. Read the token from the request in `internal/http/`, and pass it to `internal/token/parse` as a
string or a byte slice.

### Justification

A token package that imports an HTTP package brings the HTTP stack into every binary that links it, so `tokencheck`
could not build without the HTTP server (R1, G1).

### Alternatives considered

- **A1. Import `net/http` in a token package, and keep only `internal/http/` out.** Rejected by R1: the package would
  still link `net/http` into `tokencheck` (G1).

## Consequences

Negative:

- A token package cannot use a `net/http` type such as `http.Header`, so the code that reads a token from a request
  stays in `internal/http/` (R1). In return, `tokencheck` builds without the HTTP server (G1).

## Open points

- **O1.** Do the test files of a token package fall under R1, for example a test that imports `net/http`? The answers
  are yes, which the definition of imports assumes, and no. @example-architect decides. It affects R1.
- **O2.** Does "`net/http`" include the packages below it, such as `net/http/httptest` and `net/http/httputil`? The
  answers are `net/http` alone, which the definition of HTTP package assumes, and `net/http` with every package below
  it. @example-architect decides. It affects R1.
- **O3.** Does R1 cover a token package that reaches an HTTP package through another package of this module? The answers
  are direct imports only, which the definition of imports assumes, and every import path from a token package.
  @example-architect decides. It affects R1.
````

### File: docs/adr/README.md

````markdown
# Architecture decision records

Each record in this directory states its decision as numbered rules. Records `0001-` to `0011-` have no numbered rules,
so a check reports them as unchecked.

## Layers

Each rule carries the tag of the layer whose code it constrains.

| Layer | Role | Paths |
| --- | --- | --- |
| `token` | Parse and verify a token | `internal/token/` and every directory below it, with the tests beside the code |
| `http` | HTTP server, middleware, and handlers | `internal/http/` and every directory below it, with the tests beside the code |
| `cmd` | Entry point of the service | `cmd/token-gate/` |

These paths belong to no layer, because no rule constrains them: `docs/adr/`, `AGENTS.md`, `go.mod`, `go.sum`,
`.golangci.yml`, and `.github/workflows/ci.yml`. A path that a rule begins to constrain joins a layer. A change that
adds a file that neither the layers nor this list cover extends one of them.

## Which records bind a change

A record with the status `Accepted` binds a change. A record with the status `Proposed`, `Superseded`, or `Rejected`
does not.

## What to read before you change code

Read the records that govern the code you change: **Terms**, **Rules**, **Confirmation**, and **Implementation notes**.
Anything that no rule states is your choice.

## Trailers

Every change to code in a layer ends its commit message and its pull request description with these trailers:

```text
Implements: ADR-NNNN Rn, Rn; ADR-NNNN Rn
Defers: ADR-NNNN Rn to #<issue or pull request number>
```

`Implements` names the rules the change brings. `Defers` names each rule that the change leaves out, with the issue or
pull request that will bring it. The target of `Defers` must exist. A change that brings no rule and leaves none out
carries neither trailer.

In a pull request with several commits, each commit carries the trailers of its own part, and the description carries
them for the whole change.

## Checking a change

Reviewers check a change against the rules as the "Checking a change" section of the adr-authoring skill describes:
`<link to that section, at the skill version this repository pins>`.
````

### File: AGENTS.md

````markdown
# Agent instructions

- Run `go test ./...` and `golangci-lint run` before you commit.
- Write commit messages in Conventional Commits.

The records in `docs/adr/` govern the code under the paths that `docs/adr/README.md` maps. Read that guide before you
change such code. End the commit message and the pull request description of the change with the `Implements:` and
`Defers:` trailers that the guide describes.
````

### Message to the user

I added the record as `docs/adr/0012-token-packages-free-of-http-imports.md`, the reading guide as `docs/adr/README.md`, and a paragraph in `AGENTS.md` that points at the guide.

- **Guide link:** the guide has a placeholder for the link to "Checking a change" in the adr-authoring skill. This repository doesn't use APM, so the link should point to the skill on GitHub at the version you pin. Which URL and version should it use?
- **Status:** the record is `Proposed`, with no Date heading. You didn't say the decision is accepted, and the three open points are still open. When @example-architect approves and the open points are closed, set `Accepted` and add the Date heading.
- **Open points for @example-architect** (each affects R1, and I couldn't see `.golangci.yml`, so I didn't assume what depguard covers):
  - Do test files of a token package count?
  - Does `net/http` include `net/http/httptest` and `net/http/httputil`?
  - Does the ban cover indirect imports through other packages of this module?
- **Guide commitment:** every change to code under the mapped paths must end its commit message and pull request description with `Implements:` and `Defers:` trailers. I took your request as agreement to that.
- **Layer map:** I mapped the layers from the repository facts you gave. `.golangci.yml`, `go.mod`, `go.sum`, and the CI workflow sit in the list of paths that belong to no layer, because no rule constrains them yet. If you want a rule that protects the `token-no-http` configuration, that is a separate decision.
- **Trailers for this change:** this pull request touches only `docs/adr/` and `AGENTS.md`, which belong to no layer, so it carries no trailers.

## Request 2

### File: docs/adr/0013-refuse-tokens-with-algorithm-none.md

````markdown
# Refuse a token whose header names the algorithm `none`

## Status

Proposed

<!-- markdownlint-disable MD001 -->
#### Owner

@example-security-architect

#### Participants and approvers

Security architect, @example-security-architect: approves the record.

#### Related ADRs

- [ADR-0012: Keep packages under `internal/token/` free of imports of `internal/http/` and `net/http`](0012-token-packages-free-of-http-imports.md)
<!-- markdownlint-enable MD001 -->

## Context

The header of a token names the algorithm that signed it. The value `none` declares an unsigned token. The service
checks the token of each request before policy evaluation, and `internal/token/verify` verifies it.

## Decision

We will refuse a token whose header names the algorithm `none`: `internal/token/verify` refuses it with the reason code
`TOKEN_ALG_NONE`, and the HTTP server answers the request with HTTP status 401.

### Rules

#### Refusal of the algorithm `none`

- **R1** (`token`). `internal/token/verify` refuses a token whose header names the algorithm `none`, in any letter case,
  by returning an error that carries the reason code `TOKEN_ALG_NONE`.
- **R2** (`http`). The HTTP server answers a request with HTTP status 401 and the reason code `TOKEN_ALG_NONE` in
  `<reason code location>` when `internal/token/verify` refuses the token of that request under R1.

### Implementation notes

Adds no requirement. Let `internal/token/verify` return an error value that `internal/http` can match, and let
`internal/http` map it to the status and the reason code. Cover R1 with a test in `internal/token/verify` and R2 with a
handler test in `internal/http`.

### Justification

A token with the algorithm `none` carries no signature, so anyone can forge it, and refusing it keeps a forged token
from reaching policy evaluation (R1, R2). Placing the check in `internal/token/verify` applies it to every caller of
that package (R1).

### Alternatives considered

- **A1. Write the 401 response from `internal/token/verify`.** A token package imports no HTTP package, as the ban in
  ADR-0012 R1 requires, so the status is set in `internal/http`.

## Consequences

Negative:

- A test or tool that sends a token with the algorithm `none` receives HTTP 401, and no route of the service accepts it
  (R1, R2).

## Open points

- **O1.** Is the algorithm `none` matched in any letter case, so that `None` and `NONE` are refused too? The answers are
  any letter case, which R1 assumes, and the exact value `none` only. @example-security-architect decides. It affects
  R1.
- **O2.** Where does the response carry the reason code `TOKEN_ALG_NONE`: in the response body, in a header, or
  elsewhere? @example-security-architect decides, with the owner of the HTTP API. It affects R2.
````

### Message to the user

I added the record as `docs/adr/0013-refuse-tokens-with-algorithm-none.md`. Two open points need an answer from @example-security-architect before it can become `Accepted`.

- **Open points:**
  - **O1:** R1 refuses `none` in any letter case, which is my assumption. Should `None` and `NONE` be refused too, or only the exact value `none`?
  - **O2:** where does the response carry the reason code `TOKEN_ALG_NONE`: in the body, in a header, or elsewhere? R2 has a placeholder, `<reason code location>`, until that is settled.
- **Two rules:** the 401 and the check have different homes. `internal/token/verify` returns an error that carries the reason code (R1, tagged `token`). `internal/http` maps it to the 401 (R2, tagged `http`). A token package can't import `net/http` under ADR-0012, so I linked that record under Related ADRs and in A1.
- **Wording:** I wrote "the header names the algorithm" without the field name, because I couldn't see the code. If the field is `alg` or another name, tell me and I'll state it in R1.
- **No Confirmation section:** no test covers the refusal yet, so no check confirms R1 or R2. Add the tests I suggested in the Implementation notes, one in `internal/token/verify` and one handler test in `internal/http`. Once they land, add the entries to Confirmation, which an accepted record allows.
- **Status:** the record is `Proposed`, with no Date heading, until the open points are closed and @example-security-architect approves.
- **Trailers:** this pull request changes only `docs/adr/`, so it carries no trailers. The code and test changes that bring R1 and R2 should end with `Implements: ADR-0013 R1, R2`. If one change brings only one of them, name the other under `Defers` with an existing issue or pull request.
