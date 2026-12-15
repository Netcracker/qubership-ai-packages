## Request 1

### File: docs/adr/0012-token-packages-without-http.md

````markdown
# Keep the token packages free of imports of `internal/http` and `net/http`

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

The service checks the token of each request before policy evaluation. The packages under `internal/token/` parse and
verify a token. The packages under `internal/http/` hold the HTTP server, its middleware, and its handlers.

The team plans a command-line tool, `tokencheck`, that verifies tokens offline. It uses the token packages, and it has
to build without the HTTP server.

CI runs golangci-lint with the settings in `.golangci.yml` on every pull request. Those settings include the depguard
rule `token-no-http`.

### Goals

- **G1**. Let `tokencheck` use the token packages and build without the HTTP server.

## Decision

We will keep every token package free of imports of `net/http` and of the packages under `internal/http/`.

### Terms

- **token package**: a Go package whose directory is `internal/token/` or a directory under it, such as
  `internal/token/parse`. Its `_test.go` files belong to it, including the files of an external `_test` package in the
  same directory (O1).
- **imports**: a Go package imports another package when one of its files names that package in an `import`
  declaration. A package that only a dependency of the package imports does not count (O2).

### Rules

#### Imports of the token packages

- **R1** (`token`). No token package imports `net/http`, a package under `net/http` such as `net/http/httptest`,
  `example/token-gate/internal/http`, or a package under `example/token-gate/internal/http`.

### Confirmation

- **R1**: the depguard rule `token-no-http` in `.golangci.yml`, which golangci-lint runs on every pull request from
  `.github/workflows/ci.yml`.

### Implementation notes

Adds no requirement. When a token package has an outcome that the HTTP layer turns into a status code, return an error
value or a result type that the token package defines. The middleware or a handler under `internal/http/` then maps it
to the status code. A function that reads a token from an `*http.Request` belongs under `internal/http/`.

### Justification

`tokencheck` has to build without the HTTP server (G1). An import of `net/http` builds the HTTP server package into
every binary that links the token packages. An import of a package under `internal/http/` brings in the server code of
this service as well (R1).

### Alternatives considered

- **A1. Let a token package take an `*http.Request` or return an HTTP status code, and forbid only the packages under
  `internal/http/`.** Rejected by R1: `net/http` would still reach `tokencheck` through the token packages (G1).

## Consequences

Negative:

- A token package cannot use types from `net/http`, such as `http.Header`. Code that reads a token from a request, or
  maps a verification result to a status code, stays under `internal/http/` (R1).

## Open points

- **O1.** Do the `_test.go` files of a token package fall under R1? The answers are yes, as the term token package
  states now, so a test of a token package cannot use `net/http/httptest`, or no, because only files that are not tests
  reach the `tokencheck` binary. @example-architect decides. The answer affects R1 and the term token package, and the
  `files` setting of `token-no-http` has to match it.
- **O2.** Does R1 cover only the imports that a token package declares, or every package in its import graph? The term
  imports states the first, and depguard checks the first. The second also covers a third-party module that imports
  `net/http`, and it needs another check, such as one over the output of `go list -deps` for each token package.
  @example-architect decides. The answer affects R1 and the term imports.
````

### File: docs/adr/README.md

````markdown
# Reading guide for the architecture decision records

The records in this directory govern the code of this repository. Before you change code under a path that the layer
table maps, read the records that bind the change.

## Layers

A rule names the layer it constrains in parentheses after its number, such as `R1` (`token`).

| Layer | Role | Paths |
| --- | --- | --- |
| `token` | Parses and verifies a token | `internal/token/` |
| `http` | Holds the HTTP server, its middleware, and its handlers | `internal/http/` |
| `cmd` | Holds the entry points of the binaries | `cmd/` |
| `build` | Holds the Go module, the lint settings, and CI | `go.mod`, `go.sum`, `.golangci.yml`, `.github/workflows/` |

A test beside its code belongs to the layer of that code.

These paths belong to no layer: `docs/adr/` and `AGENTS.md`.

A change that adds a file that neither the layer table nor the list of paths without a layer covers adds the file to
one of them in the same change.

## Records that bind a change

`Accepted` records bind a change. `Proposed`, `Superseded`, and `Rejected` records do not.

Records `0001` to `0011` have no numbered rules, so a check of a change reports them as unchecked.

## What to read in a record

When you write code that a record governs, read its **Terms**, **Rules**, **Confirmation**, and **Implementation
notes**. **Implementation notes** recommends an approach and adds no requirement. Anything that no rule states is your
choice.

## Trailers

Every change to code under a path that the layer table maps ends its commit message and its pull request description
with two trailers:

```text
Implements: ADR-NNNN Rn, Rn; ADR-NNNN Rn
Defers: ADR-NNNN Rn to #<issue or pull request>
```

`Implements` names the rules the change brings, and it claims every case of each. `Defers` names each rule that the
change leaves out, or brings only in part, together with the existing issue or pull request that will bring the rest.
Where no issue exists yet, open one before you name it. A change that brings no rule and leaves none out, such as a
refactoring, carries neither trailer. The trailers may name a rule of a `Proposed` record.

In a pull request with several commits, each commit carries the trailers of its own part, and the description carries
them for the whole change.

## Checking a change

A change is checked against the rules as
[Checking a change in the adr-authoring skill](<URL of the adr-authoring skill at the pinned version>#checking-a-change)
describes.
````

### File: AGENTS.md

````markdown
# Agent instructions

- Run `go test ./...` and `golangci-lint run` before you commit.
- Write commit messages in Conventional Commits.

## Architecture decision records

The records in `docs/adr/` govern the code under the paths that the reading guide, `docs/adr/README.md`, maps to
layers. Read the guide before you change that code. End the commit message and the pull request description of such a
change with the `Implements:` and `Defers:` trailers that the guide describes.
````

### Message to the user

I added ADR-0012 with one rule, R1, and the reading guide your team agreed to keep, `docs/adr/README.md`. I also added a paragraph to `AGENTS.md` so that agents read the guide and add the `Implements:` and `Defers:` trailers.

ADR-0012 is `Proposed`. Two open points block acceptance, and @example-architect needs to answer both:

- **O1:** Does R1 cover the `_test.go` files of the token packages? I assumed it does, because the meeting named no exception.
- **O2:** Does R1 cover only direct imports, which depguard checks, or every package in the import graph? With direct imports only, a third-party module that imports `net/http` would still put it into `tokencheck`.

When the record is accepted:
- Set the status to `Accepted`.
- Add a `#### Date` heading with that date after the status line.
- The rule number R1 becomes fixed.

Things to confirm or decide:
- **depguard settings:** I couldn't read `.golangci.yml`. Please check that `token-no-http` denies both `net/http` and `example/token-gate/internal/http`, together with the packages under them. depguard matches by prefix, so `net/http/httptest` is covered too. Also check that its `files` setting matches the answer to O1.
- **Link to "Checking a change":** the repository doesn't use APM and pins no version of the adr-authoring skill. Which URL and version should the guide link to? Until you tell me, the link holds a visible placeholder.
- **Layers:** I mapped `cmd/` as one layer, so the planned `cmd/tokencheck` is already covered. `go.mod`, `go.sum`, `.golangci.yml`, and `.github/workflows/` are in a `build` layer. Is there any other top-level file, such as a root `README.md` or a `Dockerfile`, that the guide should map or list as belonging to no layer?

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

The service checks the token of each request before policy evaluation, and `internal/token/verify` verifies the token.

RFC 7518, section 3.6, defines `none` as the `alg` value of an Unsecured JWS, which carries no signature. Anyone can
create such a token with any claims. RFC 7515, section 4.1.1, makes the `alg` value a case-sensitive string.

## Decision

We will refuse every token whose header names the algorithm `none`, with HTTP 401 and the reason code
`TOKEN_ALG_NONE`.

### Terms

- **alg-none token**: a token whose JOSE header has the member `alg` with the string value `none`, compared
  case-sensitively (O1).

### Rules

#### Tokens without a signature

- **R1** (`token`, `http`). The service answers a request whose token is an alg-none token with HTTP 401 and the reason
  code `TOKEN_ALG_NONE`, and the request does not reach policy evaluation. The reason code is `TOKEN_ALG_NONE` also
  where the token fails another check, such as an expired `exp` claim.

### Implementation notes

Adds no requirement. Check `alg` in `internal/token/verify` before the signature and the claims, and return an error
value that identifies the reason. The middleware under `internal/http/` then maps that error to the 401 response and
its reason code, so the token packages need no HTTP types.

### Justification

An alg-none token carries no signature. If the service accepted one, any client could choose its own claims, and
policy evaluation would act on them (R1). A reason code of its own separates this refusal from the refusal of an expired
token or a bad signature. Because `TOKEN_ALG_NONE` wins over other failures, the response to a forged token names the
missing signature rather than a side effect, such as an expired claim (R1).

### Alternatives considered

- **A1. Accept an alg-none token where a setting allows unsigned tokens, such as in a test environment.** Rejected by
  R1, which has no such exception. If the setting were left on in production, the service would accept forged tokens.
- **A2. Refuse an alg-none token with the same reason code as a token whose signature does not verify.** Rejected by
  R1.

## Consequences

Negative:

- A client that sends an unsigned token, such as a local test setup, gets HTTP 401 and has to sign its tokens (R1).

## Open points

- **O1.** Is a header whose `alg` is `none` in another case, such as `None` or `NONE`, an alg-none token? The answers
  are no, as the term states now, following RFC 7515, section 4.1.1, or yes, so that every casing gets
  `TOKEN_ALG_NONE`. With the first answer, the token gets whatever verification does with an algorithm it doesn't
  support. @example-security-architect decides. The answer affects the term alg-none token and R1.
- **O2.** R1 assumes that `TOKEN_ALG_NONE` wins over the reason of every other check that the token fails. The answers
  are to keep that, or to report the first failure in the order that verification runs its checks.
  @example-security-architect decides. The answer affects R1.
````

### Message to the user

I added ADR-0013 with one rule, R1. It is `Proposed`, and two open points block acceptance. @example-security-architect needs to answer both:

- **O1:** Should `None`, `NONE`, and other casings also get `TOKEN_ALG_NONE`? The record assumes an exact, case-sensitive match, as RFC 7515 defines it.
- **O2:** Should `TOKEN_ALG_NONE` win when the token also fails another check, such as an expired claim? The record assumes it does.

When the record is accepted:
- Set the status to `Accepted`.
- Add a `#### Date` heading with that date after the status line.

Things to confirm or decide:
- **Where the reason code goes:** where does a response carry its reason code, such as in a body field or a header? This is a property of every refused request, not only of this one, so ADR-0013 doesn't say where. Does a record or a test already fix it? If nothing does, it needs a home of its own, such as a record about error responses. I can draft one if you want.
- **Tests:** because no test covers R1 yet, the record has no **Confirmation** section. I propose two tests:
  - A unit test in `internal/token/verify` that checks that an alg-none token is refused with the reason `TOKEN_ALG_NONE`.
  - A test under `internal/http/` that checks the 401, the reason code, and that policy evaluation is never called.

  When they land, add them under **Confirmation**. An accepted record allows that edit.
- **Code:** I couldn't see the code, so I can't tell whether it already meets R1 in every case, including O2's ordering. A change that brings R1, or the missing part of it, ends with `Implements: ADR-0013 R1`. If that change leaves a case for later, it names R1 under `Defers` together with an existing issue. A change that only adds the tests while R1 already holds carries neither trailer.
