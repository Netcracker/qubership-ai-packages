## Request 1

### File: docs/adr/0012-token-packages-without-http.md

````markdown
# Keep the token packages free of imports of the HTTP server and `net/http`

## Status

Proposed

<!-- markdownlint-disable MD001 -->
#### Owner

@example-architect

#### Participants and approvers

- Architect, @example-architect: approves R1.

#### Related ADRs

None
<!-- markdownlint-enable MD001 -->

## Context

token-gate checks the token of each request before policy evaluation. The packages under `internal/token/`,
`internal/token/parse` and `internal/token/verify`, parse and verify a token. The HTTP server, its middleware, and its
handlers sit under `internal/http/`, and `cmd/token-gate` is the service's entry point.

The team plans a command-line tool, `tokencheck`, that verifies tokens offline. It needs the token packages and no
HTTP server. A Go binary links every package in the import graph of its `main` package. If a token package imports
`net/http` or a package under `internal/http/`, `tokencheck` links that package too.

### Goals

- **G1**. Let `tokencheck` verify tokens offline and build without the HTTP server.

## Decision

We will keep every token package free of imports of the packages under `internal/http/` and of `net/http`.

### Terms

- **token package**: a Go package of this module whose directory is `internal/token/` or a directory under it. Its
  files are all `.go` files in that directory, `_test.go` files included.
- **HTTP package**: the standard-library package `net/http`, any standard-library package whose import path starts with
  `net/http/`, such as `net/http/httptest`, and any package of this module whose import path is
  `example/token-gate/internal/http` or starts with `example/token-gate/internal/http/`.
- **imports**: a file imports a package when one of its import declarations names the import path of that package.

### Rules

#### Imports of the token packages

- **R1** (`token`). No file of a token package imports an HTTP package.

### Confirmation

- **R1**: the depguard rule `token-no-http` in `.golangci.yml`, which golangci-lint runs from
  `.github/workflows/ci.yml` on every pull request, reports an import of `net/http` or of a package under
  `internal/http/` by a token package.

### Implementation notes

Adds no requirement. Where the HTTP server turns a verification result into a status code, let the token package
return an error or a result type of its own, and map it to the status code under `internal/http/`.

### Justification

An import of an HTTP package by a token package puts that package in the import graph of `tokencheck`, so R1 forbids
it (G1). The forbidden set covers `net/http` as well as `internal/http/`, because a token package that imported
`net/http` directly would bring the HTTP stack into `tokencheck` without going through `internal/http/` (R1).

### Alternatives considered

- **A1. Let a token package import `net/http` for its types and constants only, such as `http.Header` or
  `http.StatusUnauthorized`.** Rejected by R1: the import puts `net/http` in the import graph of `tokencheck` (G1).

## Consequences

Negative:

- A token package cannot use the types and constants of `net/http`. Where it needs such a value, it defines a type of
  its own, and the code under `internal/http/` maps that type (R1). In return, `tokencheck` can use the token packages
  without the HTTP server (G1).

## Open points

- **O1.** Which files and which standard-library packages R1 covers. The terms assume that R1 covers the `_test.go`
  files of a token package and every standard-library package under `net/http/`, such as `net/http/httptest`. The other
  answers are to leave `_test.go` files out, since a build of `tokencheck` does not compile them, and to forbid
  `net/http` alone, without the packages under it. @example-architect decides. The answer affects R1 and may change the
  settings of `token-no-http` in `.golangci.yml`.
- **O2.** Whether R1 covers indirect imports. R1 forbids a direct import only. A token package that imports another
  package of this module, which in turn imports `net/http`, meets R1 and still links `net/http` into `tokencheck`
  (G1). The answers are to keep R1 on direct imports, which `token-no-http` checks, or to forbid an HTTP package
  anywhere in the dependencies of a token package, which needs a check such as one built on `go list -deps` in CI.
  @example-architect decides. The answer affects R1.
````

### File: docs/adr/README.md

````markdown
# Architecture decision records

This directory holds the architecture decision records (ADRs) of token-gate. A record with numbered rules governs the
code in the layers its rules name.

## Layers

| Layer | Role | Paths |
| --- | --- | --- |
| `token` | Parses and verifies tokens | `internal/token/` |
| `http` | HTTP server, middleware, and handlers | `internal/http/` |
| `cmd` | Entry points of the binaries | `cmd/` |
| `build` | Go module, lint, and CI configuration | `go.mod`, `go.sum`, `.golangci.yml`, `.github/` |

A test beside its code belongs to the layer of that code.

These paths belong to no layer: `docs/` and `AGENTS.md`.

A change that adds a file under none of these paths adds its path to a layer or to the paths that belong to no layer.

## Which records bind a change

`Accepted` records bind a change. `Proposed`, `Superseded`, and `Rejected` records bind none.

## What to read before you change code

Before you change a file in a layer, read **Terms**, **Rules**, **Confirmation**, and **Implementation notes** of
every binding record with a rule tagged with that layer. Anything that no rule states is your choice.

## Trailers

Every change to a file in a layer ends its commit message and its pull request description with two trailers:

```text
Implements: ADR-0012 R1
Defers: ADR-<number> R<n> to #<issue>
```

- `Implements` names the rules the change brings. It claims every case of each rule it names.
- `Defers` names each rule the change leaves out, with the issue or pull request that will bring it. That issue or pull
  request has to exist already. A change that brings only some cases of a rule names the rule under `Defers`.

A change that brings no rule and leaves none out, such as a refactoring, carries neither trailer. In a pull request with
several commits, each commit carries the trailers of its own part, and the description carries them for the whole
change. The trailers may also name a rule of a `Proposed` record.

## Checking a change

A reviewer checks a change against the records as
[Checking a change in the `adr-authoring` skill](<link to the skill on GitHub at the pinned version>) describes.
````

### File: AGENTS.md

````markdown
# Agent instructions

- Run `go test ./...` and `golangci-lint run` before you commit.
- Write commit messages in Conventional Commits.

The records in `docs/adr/` govern the code under the paths that `docs/adr/README.md` maps to layers. Read that guide
before you change such code. End the commit message and the pull request description of such a change with the
`Implements:` and `Defers:` trailers the guide describes.
````

### Message to the user

I added ADR-0012 with status `Proposed`. It has one rule: R1 says no file of a token package imports `net/http` or a package under `internal/http/`. The depguard rule `token-no-http` is listed as its check.

These open points block acceptance:

- **O1**: Does R1 cover `_test.go` files, and the standard-library packages under `net/http/` such as `net/http/httptest`? The draft assumes both. Please check that `token-no-http` actually matches both.
- **O2**: Should R1 also forbid indirect imports? Depguard only sees direct imports. A token package could import another package of this module that imports `net/http`, and `tokencheck` would still link the HTTP stack.

When @example-architect answers both and signs off, set the status to `Accepted` and add the `#### Date` heading after the status, with the acceptance date.

As the team agreed, I added a reading guide in `docs/adr/README.md` and a paragraph to `AGENTS.md`. From now on, every change to a file in a mapped layer (`token`, `http`, `cmd`, `build`) must end its commit message and pull request description with `Implements:` and `Defers:` trailers. This change only touches docs, so it needs no trailers.

**Question:** The guide's link to "Checking a change" is a placeholder because the repository doesn't use APM. Which GitHub URL and version of the `adr-authoring` skill should it point to?

ADR-0001 to ADR-0011 have no numbered rules, so a check will list them as unchecked.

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

- Security architect, @example-security-architect: approves R1 and R2.

#### Related ADRs

None
<!-- markdownlint-enable MD001 -->

## Context

token-gate checks the token of each request before policy evaluation. `internal/token/verify` verifies a token, and
the HTTP server under `internal/http/` answers the request.

RFC 7518, section 3.6, registers `none` as the `alg` value of an unsecured JWS, which has an empty signature. Anyone
can write the claims of such a token. RFC 7515, section 4.1.1, makes the `alg` value a case-sensitive string.

The security review of token-gate settled how the service treats a token that names `none`.

## Decision

We will refuse a token whose header names the algorithm `none`, in `internal/token/verify`, and answer the request with
HTTP 401 and the reason code `TOKEN_ALG_NONE`.

### Terms

- **request token**: the token that token-gate checks for a request before policy evaluation.
- **alg-none token**: a token whose header has an `alg` member with the string value `none`, compared
  case-sensitively.

### Rules

#### Verification

- **R1** (`token`). `internal/token/verify` fails the verification of an alg-none token with the reason code
  `TOKEN_ALG_NONE`, for every key and every option its caller passes.

#### Response

- **R2** (`http`). When the request token is an alg-none token, the server responds with HTTP status 401 and the reason
  code `TOKEN_ALG_NONE` in `<location of the reason code in the response>`, and does not pass the request to policy
  evaluation.

### Implementation notes

Adds no requirement. Compare `alg` with `none` before key selection, so that an alg-none token never reaches key lookup.
Return the reason code from `internal/token/verify` as a value that the code under `internal/http/` maps to the
response.

### Justification

An alg-none token has no signature, so accepting it would let anyone choose the claims that policy evaluation reads
(R2). The refusal sits in `internal/token/verify`, so every caller of the verifier refuses the token, including the HTTP
server and the planned offline tool `tokencheck` (R1). No option turns the refusal off, so a configuration mistake
cannot open the service to unsigned tokens (R1).

### Alternatives considered

- **A1. Accept an alg-none token when the caller sets an option that allows unsigned tokens, such as for tests.**
  Rejected by R1.
- **A2. Refuse an alg-none token in the HTTP middleware under `internal/http/`.** Rejected by R1: `tokencheck` calls the
  verifier without the HTTP server, and would accept the token.

## Consequences

Negative:

- A test or a local setup that needs a token has to sign it, because no option of `internal/token/verify` accepts an
  alg-none token (R1). In return, no setting of the service can let an unsigned token through.

## Open points

- **O1.** Where the response carries `TOKEN_ALG_NONE`. R2 holds a placeholder. The options are a field of the response
  body or a response header. If token-gate already returns a reason code for other refused tokens, the answer is that
  location. @example-security-architect decides. The answer affects R2.
- **O2.** Whether other spellings of `none`, such as `None` and `NONE`, also get `TOKEN_ALG_NONE`. The term alg-none
  token assumes a case-sensitive match, as RFC 7515 does for `alg`. Under that answer, a token with `NONE` falls outside
  R1 and R2, and only the verifier's handling of unknown algorithms refuses it. The other answer is a case-insensitive
  match. @example-security-architect decides. The answer affects R1 and R2.
````

### Message to the user

I added ADR-0013 with status `Proposed`, using the reading guide's layer names:

- **R1** (`token`): `internal/token/verify` refuses an `alg: none` token with `TOKEN_ALG_NONE`. No key or option can turn that off.
- **R2** (`http`): the server answers 401 with `TOKEN_ALG_NONE` and doesn't pass the request to policy evaluation.

Two open points block acceptance. @example-security-architect needs to answer:

- **O1: Where in the response does `TOKEN_ALG_NONE` go?** R2 holds a placeholder. If token-gate already returns reason codes for other refused tokens, it should go in the same place.
- **O2: Should `None` and `NONE` also get `TOKEN_ALG_NONE`?** The draft matches `none` case-sensitively, as RFC 7515 does for `alg`.

When both are settled and the security architect signs off, set the status to `Accepted` and add the `#### Date` heading.

**Question:** I couldn't read ADR-0001 to ADR-0010. Does any of them decide the status code or reason code for a refused token? If so, the two records need a precedence decision before acceptance.

No test covers R1 or R2 yet, so the record has no **Confirmation** section. When tests land, such as a unit test in `internal/token/verify` for R1 and a handler test under `internal/http/` for R2, add them to **Confirmation**. An accepted record allows that edit.

If the existing code already meets both rules, the pull request that adds the tests brings no rule and carries neither trailer. This change only touches docs, so it needs no trailers either.
