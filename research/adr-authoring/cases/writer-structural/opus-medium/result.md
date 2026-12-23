## Request 1

### File: docs/adr/0012-token-packages-without-http.md

````markdown
# Keep the token packages free of imports of `net/http` and `internal/http`

## Status

Proposed

<!-- markdownlint-disable MD001 -->
#### Owner

@example-architect

#### Participants and approvers

Architect: @example-architect, approves the decision.

#### Related ADRs

None
<!-- markdownlint-enable MD001 -->

## Context

token-gate checks the token of each request before policy evaluation. `internal/token/parse` parses a token and
`internal/token/verify` verifies it. `internal/http` holds the HTTP server, its middleware, and its handlers. The team
plans a command-line tool, `tokencheck`, that verifies tokens offline with the token packages. The Go standard library
puts its HTTP server in `net/http`, so a binary that links `net/http` also links the server.

### Goals

- **G1**. Let `tokencheck` build from the token packages without an HTTP server.

## Decision

We will keep every Go package under `internal/token/` free of imports of `net/http` and of the packages under
`internal/http/`.

### Terms

- **token package file**: a `.go` file in `internal/token/` or in a directory under it, test files included.
- **HTTP package**: `net/http`, every standard library package whose import path starts with `net/http/`,
  `example/token-gate/internal/http`, and every package whose import path starts with
  `example/token-gate/internal/http/`.
- **imports**: a Go file imports a package when one of its import declarations names that package's import path. A
  package that the file reaches only through another package is not imported by the file.

### Rules

#### Imports of the token packages

- **R1** (`token`). No token package file imports an HTTP package.

### Confirmation

- **R1**: the depguard rule `token-no-http` in `.golangci.yml` fails when a token package file imports `net/http` or a
  package under `internal/http/`. `golangci-lint run` applies it in `.github/workflows/ci.yml` on every pull request.

### Implementation notes

Adds no requirement. Where verification needs keys from a remote source, fetch them outside the token packages, such as
in `internal/http` or in `cmd/token-gate`, and pass them to `internal/token/verify`. Let the token packages return
errors as Go values, and let `internal/http` map each error to an HTTP status.

### Justification

A binary that imports a token package links every package the token package imports, so `tokencheck` stays free of an
HTTP server only while the token packages import none (G1). Keeping `internal/http` out keeps the service's server,
middleware, and handlers out of `tokencheck`. Keeping `net/http` out as well keeps the standard library's server out,
which a token package could otherwise link without touching `internal/http` (R1).

### Alternatives considered

The architecture meeting recorded no alternatives.

## Consequences

Negative:

- A token package cannot fetch keys or other data over HTTP itself (R1). Its caller fetches them and passes them in. In
  return, `tokencheck` verifies tokens without an HTTP server (G1).

## Open points

- **O1.** Do test files count? The term **token package file** includes `_test.go` files, so a test of a token package
  cannot use `net/http/httptest`. Answers: include test files, as drafted; or exclude `_test.go` files, because a test
  binary is not part of `tokencheck`. @example-architect decides. Affects R1.
- **O2.** Do indirect imports count? The term **imports** covers only the packages a token package file names itself,
  which is what depguard checks. A third-party package that a token package imports, such as a JWKS client, can still
  import `net/http` and link the server into `tokencheck` (G1). Answers: direct imports only, as drafted; or every
  package in the import graph of a token package, checked in CI with `go list -deps`. @example-architect decides.
  Affects R1.
````

### File: docs/adr/README.md

````markdown
# Architecture decision records

The records in this directory govern the code under the paths that the layers in this guide map. Read this guide before
you change that code.

## Layers

A rule names the layer it constrains in parentheses, such as `(token)`.

| Layer | Role | Paths |
| --- | --- | --- |
| `token` | Parses and verifies a token | `internal/token/` |
| `http` | HTTP server, its middleware, and its handlers | `internal/http/` |
| `cmd` | Entry points of the binaries | `cmd/` |

A test beside its code belongs to the layer of that code.

These paths belong to no layer: `docs/`, `.github/`, `.golangci.yml`, `go.mod`, `go.sum`, and `AGENTS.md`. A path
moves into a layer once a rule constrains it. A change that adds a file outside every layer and outside this list
extends the table or the list.

## Records that bind a change

`Accepted` records bind a change. `Proposed`, `Superseded`, and `Rejected` records do not.

## What to read

Before you change code in a layer, read the **Terms**, **Rules**, **Confirmation**, and **Implementation notes** of
each binding record. Anything that no rule states is your choice.

## Trailers

Every change to a file under a layer's paths ends its commit message and its pull request description with two
trailers:

```text
Implements: ADR-NNNN Rn, Rn
Defers: ADR-NNNN Rn to #<issue or pull request>
```

`Implements` names each rule that the change brings in full. `Defers` names each rule that the change leaves out, or
brings only in part, together with an existing issue or pull request that brings the rest. A change that brings no
rule and leaves none out, such as a refactoring, carries neither trailer. In a pull request with several commits, each
commit carries the trailers for its own part, and the description carries them for the whole change.

## Checking a change

A reviewer checks a change against the rules as
[Checking a change](<URL of adr-authoring SKILL.md at the pinned version>#checking-a-change) describes.
````

### File: AGENTS.md

````markdown
# Agent instructions

- Run `go test ./...` and `golangci-lint run` before you commit.
- Write commit messages in Conventional Commits.
- The records in `docs/adr/` govern the code under the paths that [the reading guide](docs/adr/README.md) maps to
  layers. Read the guide before you change that code. End the commit message and the pull request description with the
  `Implements:` and `Defers:` trailers that the guide describes.
````

### Message to the user

I added ADR-0012 as `Proposed`, along with the reading guide `docs/adr/README.md` and a line in `AGENTS.md` that points agents at the guide. Two open points block acceptance, and both are for @example-architect to settle:

- **O1:** do test files count? If they do, tests under `internal/token/` can't use `net/http/httptest`.
- **O2:** do indirect imports count? A third-party library that imports `net/http` would still put the HTTP server into `tokencheck`.

Once both are settled and the architect approves, set the status to `Accepted` and add a `#### Date` heading with the acceptance date before `#### Owner`.

Questions:

1. What URL should the "Checking a change" link in `docs/adr/README.md` use? The repository doesn't use APM, so it needs the adr-authoring skill on GitHub at a version you pin. I left a visible placeholder there, and it needs filling in before merge.
2. Does `token-no-http` in `.golangci.yml` cover test files and `net/http/...` subpackages? I couldn't see its settings. Confirmation only covers what the linter actually checks, so anything it misses is left to a reviewer.
3. Did the meeting consider any alternatives? I wrote that none were recorded.

This change only touches `docs/` and `AGENTS.md`, so its commit doesn't need the trailers.

## Request 2

### File: docs/adr/0013-refuse-alg-none-tokens.md

````markdown
# Refuse a token whose header names the algorithm `none`

## Status

Proposed

<!-- markdownlint-disable MD001 -->
#### Owner

@example-security-architect

#### Participants and approvers

Security architect: @example-security-architect, approves the decision.

#### Related ADRs

None
<!-- markdownlint-enable MD001 -->

## Context

token-gate checks the token of each request before policy evaluation, and `internal/token/verify` verifies the token.
RFC 7518, section 3.6, defines the `alg` value `none` for a JWS that carries no signature. Anyone can produce such a
token with any claims, without a key. RFC 7515, section 4.1.1, compares `alg` values case-sensitively.

## Decision

We will refuse every token whose header names the algorithm `none`, with HTTP 401 and the reason code `TOKEN_ALG_NONE`.

### Terms

- **alg-none token**: a token whose JOSE header has an `alg` member whose value equals `none` under ASCII
  case-insensitive comparison, such as `none`, `None`, or `NONE`.

### Rules

#### Tokens with the algorithm `none`

- **R1** (`token`, `http`). `internal/token/verify` refuses an alg-none token, whatever else the token contains. The
  server answers a request that carries an alg-none token with HTTP 401 and the reason code `TOKEN_ALG_NONE`, and does
  not pass the request to policy evaluation.

### Implementation notes

Adds no requirement. Let `internal/token/verify` return a sentinel error for an alg-none token that callers match with
`errors.Is`, and let `internal/http` map that error to HTTP 401 and `TOKEN_ALG_NONE`. Read `alg` before any key lookup,
and never choose the verification algorithm from the header alone.

### Justification

An alg-none token carries no signature, so its claims prove nothing about who issued it. A verifier that takes the
algorithm from the header would accept it (R1).

### Alternatives considered

The security review recorded no alternatives.

## Consequences

Negative:

- A setup that sends unsecured tokens, such as a local test environment without a signing key, gets HTTP 401 on every
  request (R1).

## Open points

- **O1.** Which spellings of `none` count? The term **alg-none token** assumes ASCII case-insensitive comparison, so
  `None` and `NONE` also get `TOKEN_ALG_NONE`. Under the case-sensitive comparison of RFC 7515, only the exact value
  `none` counts, and this record decides nothing for the other spellings. Answers: case-insensitive, as drafted; or the
  exact value `none`. @example-security-architect decides. Affects R1.
````

### Message to the user

I added ADR-0013 as `Proposed`. One open point blocks acceptance:

- **O1:** should `None` and `NONE` also get `TOKEN_ALG_NONE`, or only the exact value `none`? @example-security-architect decides this.

Once it's settled and approved, set the status to `Accepted` and add a `#### Date` heading before `#### Owner`.

The record has no Confirmation entry yet because no test covers R1. I suggest opening an issue for two tests:

- a table test in `internal/token/verify` with `none` and the spellings O1 settles on
- a handler test in `internal/http` that checks for HTTP 401, `TOKEN_ALG_NONE`, and that policy evaluation is never called

When those tests land, name them under Confirmation. An accepted record allows that edit.

Questions:

1. Does `internal/token/verify` already refuse these tokens, and does `internal/http` already return `TOKEN_ALG_NONE`?
   - If yes, the change that adds only the tests carries no trailers.
   - If not, the change that adds the code ends with `Implements: ADR-0013 R1`.
2. Did the security review consider any alternatives? I wrote that none were recorded.
