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

- Architect, @example-architect: approves R1 and R2.

#### Related ADRs

None
<!-- markdownlint-enable MD001 -->

## Context

token-gate checks the token of each request before policy evaluation. The packages `internal/token/parse` and
`internal/token/verify` parse and verify a token. The packages under `internal/http/` hold the HTTP server, its
middleware, and its handlers.

The team plans a command-line tool, `tokencheck`, that verifies tokens offline. The tool runs without the HTTP server.
A Go binary compiles every package that its packages import, directly or through other packages. The standard library
package `net/http` holds an HTTP client and an HTTP server.

## Decision

We will keep the packages under `internal/token/` free of imports of the packages under `internal/http/` and of
`net/http`.

### Terms

- **token package**: a Go package whose directory is `internal/token` or a directory under it. Its `_test.go` files
  count as part of it, including those of an external test package such as `verify_test`.
- **HTTP server package**: a Go package whose directory is `internal/http` or a directory under it.
- **net/http package**: the standard library package `net/http`, or a package whose import path starts with
  `net/http/`, such as `net/http/httptest`.
- **imports**: a Go file of one package names the other package in an import declaration. An import through a third
  package does not count.

### Rules

#### Imports of the token packages

- **R1** (`token`). No token package imports an HTTP server package.
- **R2** (`token`). No token package imports a net/http package.

### Confirmation

- **R1**: the depguard rule `token-no-http` in `.golangci.yml` reports an import of a package under `internal/http/`
  from a package under `internal/token/`. golangci-lint runs it in `.github/workflows/ci.yml` on every pull request.
- **R2**: the same depguard rule reports an import of `net/http` from a package under `internal/token/`.

### Implementation notes

Adds no requirement. Where a token package has to report why it refused a token, return an error value defined in that
package, and let a handler in `internal/http` map the error to a status code. Code that fetches keys over HTTP can sit
outside `internal/token/` and pass the keys to the verifier through an interface that a token package defines.

### Justification

`tokencheck` has to build without the HTTP server. A token package that imports an HTTP server package would make
`tokencheck` compile the HTTP server too (R1). `net/http` holds the standard library's HTTP server, so a token package
that imports a net/http package would also put an HTTP server into `tokencheck` (R2).

### Alternatives considered

- **A1. Let a token package import `internal/http` for shared types, such as status codes or error responses.**
  Rejected by R1: `tokencheck` would then compile the HTTP server package.

## Consequences

Positive:

- A change to the HTTP server does not rebuild or retest the token packages.

Negative:

- Code that fetches keys over HTTP, such as from a JWKS endpoint, cannot sit in a token package (R2).
- If O1 keeps test files in the rules, a test in a token package cannot use `net/http/httptest` (R2).

## Open points

- **O1.** Do R1 and R2 cover the `_test.go` files of a token package? The record assumes they do, as **token package**
  states. The answers under consideration are that test files count, or that only the files `go build` compiles count,
  so that a test may use `net/http/httptest`. @example-architect decides. Affects R1 and R2.
- **O2.** Do R1 and R2 cover imports through other packages? The record assumes they cover direct imports only, as
  **imports** states, and that is all a depguard rule checks. Under that reading, a token package may import a package
  of the module that imports `internal/http`, and `tokencheck` then compiles the HTTP server. The answers under
  consideration are direct imports only, or every package in the import graph. The second needs a check beyond
  depguard, such as one built on `go list -deps` in CI. @example-architect decides. Affects R1 and R2.
- **O3.** Does R2 cover the packages under `net/http/`, such as `net/http/httptest` and `net/http/httputil`? The record
  assumes it does, as **net/http package** states, because most of them import `net/http`. The answers under
  consideration are every package whose import path starts with `net/http/` as well as `net/http`, or `net/http` alone.
  @example-architect decides. Affects R2.
````

### File: docs/adr/README.md

````markdown
# Architecture decision records

The records in this directory govern the code under the paths that the layer table maps. Read this guide, and the
records that govern a layer, before you change code in that layer.

## Layers

A rule names the layer it constrains in parentheses, such as `(token)`.

| Layer | Role | Paths |
| --- | --- | --- |
| `token` | Parses and verifies a token | `internal/token/` |
| `http` | The HTTP server, its middleware, and its handlers | `internal/http/` |
| `cmd` | The entry points of the programs | `cmd/` |
| `build` | The Go module, the lint settings, and CI | `go.mod`, `go.sum`, `.golangci.yml`, `.github/` |

A test beside its code belongs to the layer of that code.

These paths belong to no layer: `docs/adr/` and `AGENTS.md`. A path stays in this list only while no rule constrains
it.

A change that adds a file that neither the table nor this list covers adds its path to one of them.

## Which records bind a change

`Accepted` records bind a change. `Proposed`, `Superseded`, and `Rejected` records do not.

## What to read in a record

Before you write code that a record governs, read its **Terms**, **Rules**, **Confirmation**, and **Implementation
notes**. Anything that no rule states is your choice.

## Trailers

A change to code under a path that the layer table maps ends its commit message and its pull request description
with two trailers. `Implements` names the rules the change brings. `Defers` names each rule the change leaves out,
with the issue or pull request that will bring it:

```text
Implements: ADR-0012 R1
Defers: ADR-0012 R2 to #<issue number>
```

- A `Defers` target is an issue or a pull request that exists. Where none exists, open an issue first. Without an
  issue, leave the rule out of the trailers, and name it in the pull request description.
- `Implements` claims every case of a rule. A change that brings only some of the cases names the rule under
  `Defers`, with the change that brings the rest.
- A change that brings no rule and leaves none out, such as a refactoring, carries neither trailer.
- In a pull request with several commits, each commit carries the trailers of its own part, and the description
  carries them for the whole change.
- The trailers may name a rule of a `Proposed` record.

## Checking a change

A reviewer checks a change against the rules as the "Checking a change" section of the adr-authoring skill describes:
`<link to the "Checking a change" section of the adr-authoring skill, at a pinned version>`.
````

### File: AGENTS.md

````markdown
# Agent instructions

- Run `go test ./...` and `golangci-lint run` before you commit.
- Write commit messages in Conventional Commits.

## Architecture decision records

The records in `docs/adr/` govern the code under the paths that `docs/adr/README.md` maps to layers. Read that guide
before you change such code. End the commit message and the pull request description of the change with the
`Implements:` and `Defers:` trailers that the guide describes.
````

### Message to the user

I added ADR-0012 as `Proposed`, along with the reading guide in `docs/adr/README.md` and a paragraph in `AGENTS.md` that points to the guide. That paragraph commits every change to code under `internal/token/`, `internal/http/`, `cmd/`, and the build files to the `Implements:` and `Defers:` trailers. This pull request changes no code, so it needs no trailers itself.

**Questions:**

1. **Link in the guide.** Where should it point for the "Checking a change" section of the adr-authoring skill? The repository doesn't use APM and doesn't pin a version of the skill. Please send a GitHub URL at a fixed version so I can replace the placeholder.
2. **Open points.** These keep the record at `Proposed`. Can @example-architect settle them?
   - **O1:** do the rules cover test files?
   - **O2:** do they cover only direct imports, or also imports through other packages? With direct imports only, `tokencheck` can still end up compiling the HTTP server.
   - **O3:** does the `net/http` rule cover `net/http/httptest` and the other packages under `net/http/`?
3. **`token-no-http` in `.golangci.yml`.** I couldn't read its settings. Does it cover `_test.go` files and the packages under `net/http/`? If the answers to O1 and O3 differ from what the rule checks, either the rule or its Confirmation entry needs to change.
4. **Earlier records.** I could only read ADR-0011. Does any of ADR-0001 to ADR-0010 decide what `internal/token/` may import? If one does, the two records need a precedence entry.
5. **Other top-level paths.** Does the repository have any I didn't list, such as a `README.md`, a `Makefile`, or a `Dockerfile`? Each one needs a place in the layer table or in the list of paths outside any layer.
6. **Alternatives considered.** The section lists one design I wrote to match R1. Did the meeting weigh other options that should replace it?

**On acceptance:** once the open points are settled and the team signs off, set the status to `Accepted` and add the `#### Date` heading. I kept `#### Related ADRs` with `None` because the existing records include that field.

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

- [ADR-0012: Keep the token packages free of imports of the HTTP server and of `net/http`](0012-token-packages-without-http.md)
<!-- markdownlint-enable MD001 -->

## Context

token-gate verifies the token of each request in `internal/token/verify` before policy evaluation. The header of a
token names the algorithm that signed it. The algorithm `none` marks a token that carries no signature (RFC 7518,
section 3.6).

## Decision

We will refuse a token whose header names the algorithm `none`, in the token verifier, with the reason code
`TOKEN_ALG_NONE`, and the HTTP server will respond to the request with the status 401.

### Terms

- **alg-none token**: a token whose header has the parameter `alg` with the value `none` in any letter case, such as
  `none`, `None`, or `NONE`.
- **token verifier**: the package `internal/token/verify`.

### Rules

#### Refusal in the token verifier

- **R1** (`token`). The token verifier refuses an alg-none token with an error that carries the reason code
  `TOKEN_ALG_NONE`, whatever the token's signature, key, and claims.

#### Response of the HTTP server

- **R2** (`http`). When the token verifier refuses the token of a request with the reason code `TOKEN_ALG_NONE`, the
  HTTP server responds to that request with the status 401 and puts the reason code `TOKEN_ALG_NONE` in
  `<place of the reason code in the response>`.

### Implementation notes

Adds no requirement. Check the `alg` parameter before any key lookup or signature check. Return the reason code as a
value of an error type defined in `internal/token`, and map that error to the status in `internal/http`.

### Justification

A token with the algorithm `none` carries no signature, so a verifier that accepts it lets any caller forge the claims
(R1). Refusing the token in the token verifier covers every caller of the verifier, not only the HTTP server (R1). A
reason code of its own lets a client and an operator tell this refusal apart from other refused tokens (R1, R2). The
status belongs to the HTTP server because of the `net/http` import rule of ADR-0012 R2 (R2).

### Alternatives considered

- **A1. Refuse an alg-none token only in the middleware under `internal/http/`.** Rejected by R1: another caller of the
  token verifier, such as `tokencheck`, would accept the token.

## Consequences

Negative:

- An alg-none token that is also expired, or fails another check, gets only the reason code `TOKEN_ALG_NONE`, so the
  client learns about one fault only (R1).

## Open points

- **O1.** Where in the 401 response does the reason code go? The answers under consideration are a field of the
  response body, a response header, or the place where the service already returns the reason code of other refused
  tokens. @example-security-architect decides. Affects R2.
- **O2.** Does `alg-none token` cover `none` in any letter case? The record assumes it does, as **alg-none token**
  states. The answers under consideration are any letter case, or exactly `none`, in which case `None` gets the reason
  code of an unsupported algorithm. @example-security-architect decides. Affects R1.
````

### Message to the user

I added ADR-0013 as `Proposed`. It splits the decision in two:

- **R1:** the verifier in `internal/token/verify` refuses the token and returns the reason code.
- **R2:** the HTTP server turns that refusal into a 401.

I split it because ADR-0012 keeps `net/http` out of the token packages, so the verifier can't set an HTTP status itself.

**Questions:**

1. **Open points.** These block acceptance. Can @example-security-architect answer them?
   - **O1:** where in the 401 response should the reason code go? The rule has a placeholder until then.
   - **O2:** should `None` and `NONE` count as `none`?
2. **Current behavior.** What does the service do today with an `alg: none` token? If it returns a different answer, the record needs a Negative consequence that names the case and the test that shows it.
3. **Earlier records.** I could only read ADR-0011. Does any of ADR-0001 to ADR-0010 decide which reason code or status a refused token gets, or in what order the verifier runs its checks? R1 gives `TOKEN_ALG_NONE` precedence over every other fault of the token, so an earlier rule on the same case would need a precedence entry.
4. **Tracking issue.** If the verifier and the HTTP response land in separate pull requests, can you open an issue for the second one? The first pull request can then end with `Implements: ADR-0013 R1` and `Defers: ADR-0013 R2 to #<issue>`. If one pull request brings both, it ends with `Implements: ADR-0013 R1, R2`.

**Confirmation:** no test covers the check yet, so I left that section out. Add an entry for R1 and R2 as each test lands. The record accepts that edit even after it's accepted.

**No other files changed:** this record adds no layer and no path, so the reading guide stays as it is.
