## Request 1

### File: docs/adr/0012-token-packages-without-http.md

````markdown
# Keep the token packages free of imports of the HTTP server and of `net/http`

## Status

Proposed

<!-- markdownlint-disable MD001 -->
#### Owner

@example-architect

#### Participants and approvers

Architect, @example-architect: approves R1 and R2.

#### Related ADRs

None
<!-- markdownlint-enable MD001 -->

## Context

token-gate checks the token of each request before policy evaluation. The packages under `internal/token/` parse and
verify a token. The packages under `internal/http/` hold the HTTP server, its middleware, and its handlers.

The team plans a command-line tool, `tokencheck`, that verifies tokens offline. It has to build without the HTTP server.
Go compiles and links every package that a program imports, directly or through another package, and runs the `init`
functions of each one. `net/http` holds the HTTP server of the Go standard library.

## Decision

We will keep every package under `internal/token/` free of imports of the packages under `internal/http/` and of
`net/http`, so that `tokencheck` can build without the HTTP server.

### Terms

- **token package**: a Go package whose directory is under `internal/token/`, such as `internal/token/parse` and
  `internal/token/verify`.
- **imports**: a token package imports a package when a Go file in the token package's directory, a `_test.go` file
  included, names that package in an `import` declaration.

### Rules

#### Imports of the token packages

- **R1** (`token`). No token package imports `example/token-gate/internal/http` or a package whose import path starts
  with `example/token-gate/internal/http/`.
- **R2** (`token`). No token package imports `net/http` or a package whose import path starts with `net/http/`.

### Confirmation

- **R1**: the depguard rule `token-no-http` in `.golangci.yml` reports a token package that imports a package under
  `internal/http/`. golangci-lint runs it on every pull request in `.github/workflows/ci.yml`.
- **R2**: the same depguard rule reports a token package that imports `net/http`.

### Implementation notes

Adds no requirement. Where the result of a token package decides an HTTP status, return an error or a result type of the
token package, and let the middleware in `internal/http` map it to the status. Read the token from the request in
`internal/http`, and pass it to the token packages as a string or a byte slice.

### Justification

`tokencheck` has to build without the HTTP server. A token package that imports `internal/http` puts the HTTP server into
the build of every program that uses the token package (R1). `net/http` holds the HTTP server of the standard library,
so the same reason keeps it out of the token packages (R2).

### Alternatives considered

- **A1. Let a token package use the types of `net/http`, such as `http.Request` or `http.Header`, to read the token from
  a request.** Rejected by R2: the import puts `net/http` into the build of `tokencheck`, which reads its tokens from no
  request.
- **A2. Let a token package import a package under `internal/http` as long as `tokencheck` calls nothing in it.**
  Rejected by R1: Go compiles and links an imported package, and runs its `init` functions, whether or not the program
  calls it.

## Consequences

Negative:

- Code that reads a token from a request, or that maps a failed verification to an HTTP status, lives in
  `internal/http`, away from the token package whose result it handles (R1, R2).

## Open points

- **O1.** Do R1 and R2 cover `_test.go` files? The term **imports** assumes that they do, because depguard checks test
  files unless `.golangci.yml` excludes them. Under the other answer, a test of `internal/token/verify` may import
  `net/http/httptest`, for example to serve keys, since tests are not linked into `tokencheck`. @example-architect
  decides. Affects R1 and R2.
- **O2.** Do R1 and R2 also forbid indirect imports? The term **imports** assumes direct imports only, which is what
  depguard checks. Under that answer, a token package that imports another package of this module, which in turn
  imports `internal/http`, meets R1 and still puts the HTTP server into the build of `tokencheck`. Under the other
  answer, a token package also may not import a package that imports `internal/http` or `net/http`, directly or not.
  Depguard does not see indirect imports, so the check would be a CI step that runs `go list -deps` on each token
  package. @example-architect decides. Affects R1 and R2.
````

### File: docs/adr/README.md

````markdown
# Architecture decision records

The records in this directory govern the code of token-gate. Each record states its requirements as numbered rules,
such as `ADR-0012 R1`, and tags each rule with the layer whose code it constrains.

## Layers

| Layer | Role | Paths |
| --- | --- | --- |
| `token` | Parses and verifies a token | `internal/token/` |
| `http` | The HTTP server, its middleware, and its handlers | `internal/http/` |
| `cmd` | The entry points of the programs | `cmd/` |
| `build` | The Go module, the linter settings, and CI | `go.mod`, `go.sum`, `.golangci.yml`, `.github/` |

A test beside its code belongs to the layer of that code.

These paths belong to no layer: `docs/adr/` and `AGENTS.md`.

A change that adds a file that neither the table nor that list covers extends one of them in the same change.

## Which records bind a change

`Accepted` records bind a change. `Proposed`, `Superseded`, and `Rejected` records do not.

## Writing code under a record

Before you change code in a layer, read the records whose rules carry that layer's tag. Read their **Terms**,
**Rules**, **Confirmation**, and **Implementation notes**. Anything that no rule states is your choice.

## Trailers

Every change to code under the paths in the layer table ends its commit message and its pull request description with
two trailers:

```text
Implements: ADR-0012 R1, R2; ADR-0013 R1
Defers: ADR-0013 R2 to #42
```

- `Implements` names each rule that the change brings, in every case the rule describes.
- `Defers` names each rule that the change leaves out, or brings only in part, with the existing issue or pull request
  that will bring the rest. Where no such issue exists yet, open one first, or leave the rule out of the trailers and
  say in the description which rules wait for a change.

A change that brings no rule and leaves none out, such as a refactoring, carries neither trailer. In a pull request with
several commits, each commit carries the trailers of its own part, and the description carries them for the whole
change.

## Checking a change

A reviewer checks a change against the rules as described in
[Checking a change](<link to the "Checking a change" section of the adr-authoring skill at the pinned version>).
````

### File: AGENTS.md

````markdown
# Agent instructions

- Run `go test ./...` and `golangci-lint run` before you commit.
- Write commit messages in Conventional Commits.

The records in `docs/adr/` govern the code under the paths that `docs/adr/README.md` maps to layers. Read that guide
before you change such code, and end the commit message and the pull request description with the `Implements:` and
`Defers:` trailers that it describes.
````

### Message to the user

I added ADR-0012 as `Proposed`, with no Date heading. Two open points block acceptance, and @example-architect needs to answer both:

- **O1:** Do the rules also cover `_test.go` files? I assumed yes, because depguard checks test files by default.
- **O2:** Are indirect imports forbidden too? I assumed only direct imports, because that's all depguard checks. With direct imports only, a token package can still pull in the HTTP server through another internal package.

Please also confirm that `token-no-http` in `.golangci.yml` matches those answers. I couldn't see that file. Once both answers are in and the architect approves, set the status to `Accepted` and add `#### Date` above `#### Owner`.

You already agreed to keep a reading guide and to use the trailers, so I added `docs/adr/README.md`. I also added a paragraph to `AGENTS.md` that points to the guide.

Questions:

1. **Link to the skill:** The guide links to the "Checking a change" section of the adr-authoring skill. The repository doesn't use APM, so it has no deployed copy and no pinned version. Which GitHub URL and version should the link use? I left a visible placeholder in its place.
2. **Paths:** I only know the paths listed in the facts. Are there other top-level files or directories, such as `README.md`, `LICENSE`, or a `Makefile`? Each one needs a layer or a place in the no-layer list. Otherwise a reviewer reports every change to it as a guide error.

I could only see `0011-`. If a record from `0001-` to `0010-` already decides which packages the token code may import, tell me so I can resolve the overlap.

This change only touches `docs/adr/` and `AGENTS.md`, so it carries no trailers. A suitable commit subject is `docs(adr): add ADR-0012 and the reading guide for the records`.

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

Security architect, @example-security-architect: approves R1.

#### Related ADRs

None
<!-- markdownlint-enable MD001 -->

## Context

token-gate checks the token of each request before policy evaluation. The JOSE header of a token names the token's
algorithm in the member `alg`. RFC 7518, section 3.6, registers the value `none` for an unsecured JWS, whose signature
is empty, so its claims carry no proof of who issued them. RFC 7515, section 4.1.1, makes the value of `alg`
case-sensitive.

## Decision

We will refuse every request whose token names the algorithm `none` in its header, with HTTP status 401 and the reason
code `TOKEN_ALG_NONE`.

### Terms

- **request token**: the token that token-gate checks for a request before policy evaluation.
- **alg-none token**: a request token whose JOSE header holds the member `alg` with the string value `none`, matched
  exactly and case-sensitively.
- **refuses**: token-gate answers the request itself and does not pass it to policy evaluation.
  `internal/token/verify` meets a rule that uses this word by returning an error that carries the rule's reason code.

### Rules

#### Unsecured tokens

- **R1** (`token`, `http`). token-gate refuses an alg-none token with HTTP status 401 and the reason code
  `TOKEN_ALG_NONE`, whatever the signature part of the token holds.

### Implementation notes

Adds no requirement. Check `alg` in `internal/token/verify` before any key lookup or signature check, and return an
error that carries `TOKEN_ALG_NONE`. Let the middleware in `internal/http` map that error to status 401, so that
`internal/token/verify` needs no import of `net/http`.

### Justification

Anyone can write an unsecured token with any claims, because it has no signature. Refusing it before policy evaluation
keeps forged claims out of policy decisions (R1). A reason code of its own lets a client and an operator tell this
refusal apart from other token failures (R1).

### Alternatives considered

- **A1. Refuse an alg-none token with the same reason code that every other failed signature check gets.** Rejected by
  R1: a shared code hides an attempt to skip signature verification among ordinary failures.

## Consequences

Negative:

- A client that sends unsecured tokens, such as a test setup with a development identity provider set to `none`, gets
  status 401 from token-gate (R1).

## Open points

- **O1.** Does an alg-none token include a token whose `alg` is `none` in another case, such as `None` or `NONE`? The
  term **alg-none token** assumes that it does not, because RFC 7515 makes `alg` case-sensitive and RFC 7518 registers
  only `none`. Under that answer, R1 does not decide what token-gate does with such a token. Under the other answer,
  such a token also gets status 401 and `TOKEN_ALG_NONE`. @example-security-architect decides. Affects R1.
````

### Message to the user

I added ADR-0013 as `Proposed`, with no Date heading. One open point blocks acceptance:

- **O1:** Should `None`, `NONE`, and other case variants of `alg` also get `TOKEN_ALG_NONE`? I assumed only the exact value `none`, because `alg` is case-sensitive. With that answer, no record decides what happens to the other variants.

If @example-security-architect wants the variants covered, or wants any algorithm outside an approved set refused, that set of algorithms is a separate decision. I can draft it as a separate record. Once O1 is settled and the security architect approves, set the status to `Accepted` and add `#### Date` above `#### Owner`.

**No test yet:** No test covers the check, so the record has no **Confirmation** section. Adding a test is not a rule of its own. I suggest opening a Task issue titled "Test that token-gate refuses an alg-none token with 401 and `TOKEN_ALG_NONE` (ADR-0013 R1)". Once the test lands, add it under **Confirmation**. An accepted record allows that edit.

**Where the reason code appears:** The record doesn't say whether the reason code goes in a field of the response body, in a header, or in a log record. That choice applies to every refusal, not just this one, so it doesn't belong in this record. No record decides it yet. Should I draft a record on how token-gate reports a refused request?

**Status 401:** The rule is tagged with both `token` and `http`. `internal/token/verify` returns the reason code, and the middleware in `internal/http` sends the 401. This keeps `verify` free of `net/http`, as ADR-0012 requires.

I could only see `0011-`. If a record from `0001-` to `0010-` already decides the status or reason code for a refused token, tell me so I can resolve the conflict.

This change only touches `docs/adr/`, so it carries no trailers.
