## Request 1

### File: docs/adr/0012-keep-token-packages-free-of-http-imports.md

````markdown
# Keep the packages under `internal/token/` free of imports of `internal/http/` and `net/http`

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

token-gate checks the token of each request before policy evaluation. The packages under `internal/token/` parse and
verify a token. The packages under `internal/http/` hold the HTTP server, its middleware, and its handlers.

The team plans a command-line tool, `tokencheck`, that verifies tokens offline. It has to build without the HTTP server.
The Go linker includes `net/http`, and the HTTP server in it, in every binary that imports `net/http` directly or
through another package.

`.golangci.yml` defines the depguard rule `token-no-http`. CI runs golangci-lint with that file on every pull request.

## Decision

We will keep every token package free of imports of the packages under `internal/http/` and of `net/http`.

### Terms

- **token package**: a Go package whose directory is `internal/token/` or a directory under it. Files whose names end
  in `_test.go` are not part of it (O1).
- **imports**: a token package imports a package when one of its files names the import path of that package in an
  import declaration. A package that a token package reaches only through another package is not imported (O2).

### Rules

#### Imports of the token packages

- **R1** (`token`). No token package imports `example/token-gate/internal/http` or a package whose import path starts
  with `example/token-gate/internal/http/`.
- **R2** (`token`). No token package imports `net/http` or a package whose import path starts with `net/http/`.

### Confirmation

- **R1**: the depguard rule `token-no-http` in `.golangci.yml` fails golangci-lint, which CI runs on every pull request,
  when a token package imports a package under `internal/http/`.
- **R2**: the same depguard rule fails golangci-lint when a token package imports `net/http`.

### Implementation notes

Adds no requirement. A token package reports a refused token as an error value of its own, and the code under
`internal/http/` maps that error to a status code and a response. A token package that needs keys gets them from its
caller, so the code that fetches keys over HTTP stays outside `internal/token/`.

### Justification

`tokencheck` builds the token packages without the HTTP server only if no token package imports `net/http` (R2). Every
package under `internal/http/` imports `net/http`. An import of one of them would also make the token packages depend on
the server code that calls them (R1).

### Alternatives considered

- **A1. Import `net/http` in a token package for its status constants, such as `http.StatusUnauthorized`.** Rejected by
  R2: the import links the HTTP server into `tokencheck`.
- **A2. Build `tokencheck` with a build tag that leaves the HTTP code out of the token packages.** Every token package
  would then keep two variants of its files, and a missing tag would bring the HTTP server back without a lint failure.

## Consequences

Negative:

- A token package cannot fetch keys or token metadata over HTTP itself (R2). That code has to sit outside
  `internal/token/`, and the token packages receive its results from their caller.

## Open points

- **O1.** Do R1 and R2 cover the `_test.go` files of a token package? The answers are no, because `tokencheck` builds
  without test files, or yes, which forbids tests that start a server with `net/http/httptest`. The record assumes no.
  @example-architect decides. Affects R1 and R2.
- **O2.** Do R1 and R2 cover a package that a token package reaches through another package, such as a module outside
  the repository that imports `net/http`? The answers are no, which matches what `token-no-http` checks, or yes, which
  needs a check of the full dependency list, such as `go list -deps`. The record assumes no. @example-architect decides.
  Affects R1 and R2.
````

### File: docs/adr/README.md

````markdown
# Architecture decision records

The records in this directory state architecture decisions for token-gate. A record from `0012-` on states its
requirements as numbered rules, such as `ADR-0012 R1`, and a change to the code a record governs is checked against
those rules.

## Layers

Each rule carries the tag of the layer whose code it constrains.

| Layer | Role | Paths |
| --- | --- | --- |
| `token` | Parses and verifies tokens | `internal/token/` |
| `http` | Serves HTTP: the server, its middleware, and its handlers | `internal/http/` |
| `cmd` | Entry points of the binaries | `cmd/` |

A test beside its code belongs to the layer of that code.

These paths belong to no layer, because no rule constrains them: `docs/adr/`, `.github/`, `.golangci.yml`, `go.mod`,
`go.sum`, and `AGENTS.md`. A change that adds a file outside these paths and outside the layers adds it to the table
or to this list.

## Which records bind a change

`Accepted` records bind a change. `Proposed`, `Superseded`, and `Rejected` records do not.

## Writing code under a record

Before you change code in a layer, read these sections of every binding record with a rule tagged with that layer:
**Terms**, **Rules**, **Confirmation**, and **Implementation notes**. Anything that no rule states is your choice.

## Trailers

A change to a file in a layer ends its commit message and its pull request description with two trailers:

```text
Implements: ADR-<number> R<rule>, R<rule>
Defers: ADR-<number> R<rule> to #<issue or pull request>
```

- `Implements` names each rule the change brings, in every case the rule describes.
- `Defers` names each rule the change leaves out, or brings only in part, with the existing issue or pull request that
  will bring the rest. Where no issue exists yet, open one. Until it exists, leave the rule out of the trailers and say
  in the description which rules wait for a change that has no issue.

A change that brings no rule and leaves none out, such as a refactoring, carries neither trailer. In a pull request with
several commits, each commit carries the trailers of its own part, and the description carries them for the whole
change.

## Checking a change

A reviewer checks a change against the rules as
[Checking a change](<URL of the adr-authoring skill at the pinned version>#checking-a-change) describes.
````

### File: AGENTS.md

````markdown
# Agent instructions

- Run `go test ./...` and `golangci-lint run` before you commit.
- Write commit messages in Conventional Commits.

The records in `docs/adr/` govern the code under the paths that `docs/adr/README.md` maps to layers. Read that guide
before you change such code. End the commit message and the pull request description of such a change with the
`Implements:` and `Defers:` trailers that the guide describes.
````

### Message to the user

I added ADR-0012 as `Proposed`, the reading guide in `docs/adr/README.md`, and a paragraph in `AGENTS.md` that points agents at the guide. You already agreed to the guide and the trailers, so from now on every change under `internal/token/`, `internal/http/`, or `cmd/` ends its commit message and pull request description with `Implements:` and `Defers:`. This change only touches `docs/adr/` and `AGENTS.md`, so it carries neither trailer.

Two open points keep the record at `Proposed`. @example-architect needs to answer both:

- **O1**: Do the rules cover `_test.go` files? The record assumes they don't, because `tokencheck` builds without test files.
- **O2**: Do the rules cover imports that come in through another package, such as a third-party module that imports `net/http`? `token-no-http` only sees direct imports, and an indirect import would still link the HTTP server into `tokencheck`. The record assumes they don't.

Once both are answered and the architect signs off, set the status to `Accepted` and add a `#### Date` heading with the acceptance date. Put it after the status line, inside the markdownlint comments, the same way ADR-0011 does.

Questions:

1. **Skill link:** The repository doesn't use APM. The guide therefore links to the adr-authoring skill on GitHub at a pinned version. Which repository URL and version should it use? Until you tell me, the link has a visible placeholder.
2. **Scope of `token-no-http`:** I couldn't see `.golangci.yml`. Does the rule deny `net/http` as a prefix, so that it also catches `net/http/httptest` and `net/http/httputil`? Does it check test files? R2 forbids those subpackages, and the answer to O1 decides whether test files count. The entries under **Confirmation** are only true if the rule covers the same cases.

Records 0001 to 0011 have no numbered rules, so a change check lists them as unchecked.

## Request 2

### File: docs/adr/0013-refuse-tokens-with-alg-none.md

````markdown
# Refuse a token whose header names the algorithm `none` with HTTP 401 and `TOKEN_ALG_NONE`

## Status

Proposed

<!-- markdownlint-disable MD001 -->
#### Owner

@example-security-architect

#### Participants and approvers

- Security architect, @example-security-architect: approves R1.

#### Related ADRs

None
<!-- markdownlint-enable MD001 -->

## Context

token-gate checks the token of each request before policy evaluation. RFC 7518, section 3.6, defines the `alg` value
`none` for a token that has no signature, so anyone can write such a token with any claims. RFC 7515, section 4.1.1,
makes the `alg` value case-sensitive.

The security review found that refusing these tokens is a decision that no record states. No test covers the refusal.

## Decision

We will refuse every alg-none token in `internal/token/verify`, and the service will answer the request with HTTP 401
and the reason code `TOKEN_ALG_NONE`.

### Terms

- **alg-none token**: a token whose header has the member `alg` with the string value `none`, compared
  case-sensitively.

### Rules

#### Tokens with the algorithm `none`

- **R1** (`token`, `http`). The service answers a request whose token is an alg-none token with HTTP 401 and the reason
  code `TOKEN_ALG_NONE`, and the request does not reach policy evaluation. `internal/token/verify` refuses the alg-none
  token, whatever its signature part holds and whatever keys the service has configured.

### Implementation notes

Adds no requirement. `internal/token/verify` returns an error value that identifies the alg-none token, and the code
under `internal/http/` maps that error to HTTP 401 and `TOKEN_ALG_NONE`. A test in `internal/token/verify` can cover the
refused token, and a test in `internal/http/` can cover the status, the reason code, and the request that does not reach
policy evaluation.

### Justification

A token with the algorithm `none` carries no signature, so accepting it would let any caller choose its own claims
(R1). A reason code of its own lets an operator tell a forged token apart from a token with a bad signature (R1). The
refusal sits in `internal/token/verify`, so every caller of the package refuses alg-none tokens, including a tool that
verifies tokens offline (R1).

### Alternatives considered

- **A1. Refuse `none` as one more unsupported algorithm, with the reason code of unsupported algorithms.** Rejected by
  R1: the response has to carry `TOKEN_ALG_NONE`.
- **A2. Refuse alg-none tokens in the HTTP middleware.** Rejected by R1: a caller of `internal/token/verify` outside the
  HTTP server would then accept them.

## Consequences

Negative:

- A client or a test setup that sends unsigned tokens gets HTTP 401 with `TOKEN_ALG_NONE` (R1). It has to sign its
  tokens.
````

### Message to the user

I added ADR-0013 as `Proposed`. Its one rule, R1, carries both the `token` and `http` tags. The refusal happens in `internal/token/verify`, but ADR-0012 R2 doesn't allow that package to import `net/http`. So the 401 and the reason code have to come from the code under `internal/http/`, and a reviewer has to check both layers.

No test covers R1, so the record has no **Confirmation** section. Even on an accepted record, you can add a Confirmation entry for R1 once tests land. Those tests add no rule and leave none out, so their change carries neither trailer. I suggest you open an issue for the tests. This change only touches `docs/adr/`, so it carries no trailers either.

I couldn't see the code. Before @example-security-architect accepts the record, check that `internal/token/verify` refuses the token and that `internal/http/` answers with 401 and `TOKEN_ALG_NONE`. Once the architect signs off, set the status to `Accepted` and add the `#### Date` heading.

Questions:

1. **Casing:** `alg` values are case-sensitive, so the record covers exactly `none`. Should `None`, `NONE`, and other spellings also get `TOKEN_ALG_NONE`? The alternative is the code the service uses for any other unsupported algorithm. If you want them included, I'll widen the term.
2. **Where the reason code goes:** R1 assumes the service already has one place in its error response for a reason code. If it doesn't, which field should hold `TOKEN_ALG_NONE`? Clients match that field, so R1 should name it.
