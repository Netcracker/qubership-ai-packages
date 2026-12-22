## Request 1

### File: docs/adr/0012-keep-token-packages-free-of-http.md

````markdown
# Keep the token packages free of imports of the HTTP server and `net/http`

## Status

Proposed

<!-- markdownlint-disable MD001 -->
#### Owner

@example-architect

#### Participants and approvers

Architect, @example-architect: approves the decision.

#### Related ADRs

None
<!-- markdownlint-enable MD001 -->

## Context

The packages under `internal/token/` parse and verify the token of a request. The HTTP server, its middleware, and its
handlers are under `internal/http/`. The team plans a command-line tool, `tokencheck`, that verifies tokens offline
with the packages under `internal/token/`, and it has to build without the HTTP server.

A Go binary contains every package that its packages import, directly or through other packages. One import of a
package under `internal/http/`, or of `net/http`, from a package under `internal/token/` therefore puts the HTTP stack
into `tokencheck`.

### Goals

- **G1**. Let `tokencheck` build without the HTTP server.

## Decision

We will keep every package under `internal/token/` from importing the packages under `internal/http/` and `net/http`.

### Terms

- **token package**: a Go package whose directory is `internal/token/` or a directory under it.
- **imports**: a Go file of the package, `_test.go` files included, names the package in an import declaration. An
  import through another package is not a member (O1).

### Rules

#### Imports of the token packages

- **R1** (`token`). No token package imports `example/token-gate/internal/http` or a package whose import path starts
  with `example/token-gate/internal/http/`.
- **R2** (`token`). No token package imports `net/http` or a package whose import path starts with `net/http/`.

### Confirmation

- **R1**, **R2**: the depguard rule `token-no-http` in `.golangci.yml`. golangci-lint runs it on every pull request
  through `.github/workflows/ci.yml`.

### Implementation notes

Adds no requirement. Where code in a token package needs an HTTP concept, such as a status code for a failed check,
give it a type of its own package, such as an error that carries a reason code. Let `internal/http` map that type to
the HTTP response. `tokencheck` then imports the token packages and nothing under `internal/http/`.

### Justification

The HTTP server reaches the `tokencheck` binary only through an import. Forbidding imports of the server's packages
(R1) and of the standard library's HTTP package (R2) lets `tokencheck` build without the server (G1). The depguard rule
fails the pull request that adds such an import, so the problem shows before anyone builds `tokencheck` (R1, R2).

### Alternatives considered

- **A1. Import `net/http` in a token package for its types or constants, such as `http.Header` or
  `http.StatusUnauthorized`.** Rejected by R2: the import puts the HTTP stack into `tokencheck` (G1).

## Consequences

Negative:

- Code in a token package cannot read a token from an `http.Request` or return an HTTP status (R1, R2). `internal/http`
  extracts the token and maps each result of the token packages to a response. In return, `tokencheck` builds without
  the server (G1).

## Open points

- **O1.** Do R1 and R2 also cover a package that a token package imports through another package? The answers under
  consideration: (a) direct imports only, which the depguard rule `token-no-http` checks; (b) every package in the
  import graph of a token package, which a check of the output of `go list -deps ./internal/token/...` would confirm.
  Answer (b) covers G1 completely, and answer (a) leaves a gap through a third-party module or another package of this
  repository. @example-architect decides. It affects R1, R2, and the term **imports**.
- **O2.** Do `_test.go` files count under **imports**? The term counts them, as an assumption. The answers under
  consideration: (a) they count, so a test of a token package cannot use `net/http/httptest`; (b) they do not count,
  because test files do not go into the `tokencheck` binary. Whether the depguard rule checks test files depends on its
  `files` setting. @example-architect decides. It affects R1, R2, and the term **imports**.
````

### File: docs/adr/README.md

````markdown
# Architecture decision records

The records in this directory govern the code under the paths that **Layers** maps. Records from `0012-` on state
their requirements as numbered rules, such as `ADR-0012 R1`, and each change to that code is checked against them.

## Layers

A rule names the layer it constrains in parentheses after its number, such as `R1` (`token`). Tests beside their code
belong to the layer of that code.

| Layer | Role | Paths |
| --- | --- | --- |
| `token` | Parsing and verifying a token | `internal/token/` |
| `http` | The HTTP server, its middleware, and its handlers | `internal/http/` |
| `cmd` | The entry points of the programs | `cmd/` |

These paths belong to no layer, because no rule constrains them: `docs/`, `.github/`, `.golangci.yml`, `go.mod`,
`go.sum`, `AGENTS.md`, and the other files at the repository root. When a rule starts to constrain one of them, move it
into a layer. A change that adds a file under none of the paths on this page adds its path to a layer or to this list.

## Which records bind a change

`Accepted` records bind a change. `Proposed`, `Superseded`, and `Rejected` records do not. Records `0001-` to `0011-`
have no numbered rules, so a check of a change lists them as unchecked.

## Writing code under a record

Before you change code under a layer, read the **Terms**, **Rules**, **Confirmation**, and **Implementation notes** of
each record whose rules name that layer. Anything that no rule states is your choice.

## Trailers

Every change to code under a layer ends its commit message and its pull request description with two trailers:

```text
Implements: ADR-NNNN Rn, Rn
Defers: ADR-NNNN Rn to #<issue or pull request>
```

`Implements` names each rule the change brings in full. `Defers` names each rule of a binding record that the change
leaves unmet in part or in whole, with the issue or pull request that will bring the rest. That issue or pull request
has to exist. Where none exists, leave the rule out of the trailers, and say in the pull request description which
rules wait for a change that has no issue yet. A change that brings no rule and leaves none unmet, such as a
refactoring, carries neither trailer. In a pull request with several commits, each commit carries the trailers of its
own part, and the description carries them for the whole change.

## Checking a change

A change is checked as [Checking a change](<URL of adr-authoring SKILL.md at the pinned version>#checking-a-change)
in the `adr-authoring` skill describes.
````

### File: AGENTS.md

````markdown
# Agent instructions

- Run `go test ./...` and `golangci-lint run` before you commit.
- Write commit messages in Conventional Commits.
- The architecture decision records in `docs/adr/` govern the code under the paths that `docs/adr/README.md` maps to
  layers. Read that guide before you change such code, and end the commit message and the pull request description
  with the `Implements:` and `Defers:` trailers it describes.
````

### Message to the user

I wrote the decision as ADR-0012 with two rules: R1 forbids imports of `internal/http/` and R2 forbids imports of `net/http`. The depguard rule `token-no-http` is listed as their check. Since the team agreed to keep a reading guide and to use the trailers, I added `docs/adr/README.md` and a paragraph in `AGENTS.md` that points to it. This change touches no layer path, so it needs neither trailer.

The record stays `Proposed` because two open points block acceptance. Once @example-architect answers them and approves the record, set the status to `Accepted` and add a `#### Date` heading with the acceptance date.

- **O1:** Should the rules cover only direct imports, or every package in the import graph? depguard checks only direct imports. That leaves a way for `net/http` to get into `tokencheck` through another package.
- **O2:** Do `_test.go` files count? I assumed they do. Please check that the `files` setting of `token-no-http` matches whichever answer you choose.

Things to check or decide:

- **Subpackages of `net/http`:** R2 also forbids packages under `net/http/`, such as `net/http/httptest`, because the meeting notes leave them open. Please check that `token-no-http` denies them too, or tell me to narrow R2.
- **Link URL:** the guide's link to "Checking a change" has a placeholder. The repository doesn't use APM, so the link has to point to the `adr-authoring` skill on GitHub at a pinned version. Which URL and version should it use?
- **Alternatives:** the meeting notes listed no alternatives. I added A1 (importing `net/http` for its types or constants) myself, as the obvious option R2 rules out. Remove it if the meeting didn't discuss it.
- **Older records:** records 0001 to 0011 have no numbered rules, so a check will list them as unchecked.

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

Security architect, @example-security-architect: approves the decision.

#### Related ADRs

- [ADR-0012: Keep the token packages free of imports of the HTTP server and `net/http`](0012-keep-token-packages-free-of-http.md)
<!-- markdownlint-enable MD001 -->

## Context

The `alg` parameter in a token's header names the algorithm that signs the token. The value `none` marks an unsecured
token, which carries no signature (RFC 7518, section 3.6). Anyone can therefore create such a token with any claims.
The service verifies the token of each request in `internal/token/verify` before policy evaluation, and the planned
command-line tool `tokencheck` verifies tokens offline with the same package.

## Decision

We will refuse a token whose header names the algorithm `none`, with HTTP status 401 and the reason code
`TOKEN_ALG_NONE`.

### Terms

- **token with the algorithm `none`**: a token whose header has the `alg` parameter with the value `none`, in
  lowercase. A value in another letter case, such as `None`, is not a member (O1).
- **refuse**: `internal/token/verify` returns an error that carries a reason code.

### Rules

#### Tokens with the algorithm `none`

- **R1** (`token`, `http`). `internal/token/verify` refuses a token with the algorithm `none` with the reason code
  `TOKEN_ALG_NONE`, also where the token fails another check. The HTTP server answers a request that carries a token
  with the algorithm `none` with status 401 and the reason code `TOKEN_ALG_NONE` in
  `<the place in the response that carries the reason code>`.

### Implementation notes

Adds no requirement. Check the `alg` parameter before any other check of the token, so that the reason code doesn't
depend on the order of the checks. Let `internal/http` read the reason code from the error and map it to the response.

### Justification

A token with the algorithm `none` carries no signature, so accepting it would let anyone choose the claims that policy
evaluation reads (R1). The check sits in `internal/token/verify`, so `tokencheck` refuses such a token without the HTTP
server. `internal/http` sets the status 401 because the token packages fall under the `net/http` import rule of
ADR-0012 R2 (R1).

### Alternatives considered

- **A1. Accept a token with the algorithm `none` when its signature is empty, as RFC 7518 permits for an unsecured
  token.** Rejected by R1.

## Consequences

Positive:

- `tokencheck` gets the same reason code for a token with the algorithm `none` as the HTTP server, because both use
  `internal/token/verify`.

Negative:

- A token with the algorithm `none` that also fails another check, such as an expired one, gets `TOKEN_ALG_NONE`, not
  the reason code of the other check (R1). In return, every unsigned token gets one reason code, whatever order the
  checks run in.

## Open points

- **O1.** Does a value of `alg` in another letter case, such as `None` or `NONE`, count as the algorithm `none`? The
  answers under consideration: (a) only the lowercase `none`, because `alg` values are case-sensitive (RFC 7515,
  section 4.1.1), and another case gets whatever reason code `internal/token/verify` gives an algorithm it doesn't
  support; (b) any letter case. The term assumes (a). @example-security-architect decides. It affects R1 and the term
  **token with the algorithm `none`**.
- **O2.** Where does the response carry the reason code? The answers under consideration: a field of the response
  body, a response header, or only the log record of the request. @example-security-architect decides. It affects R1.
````

### Message to the user

I wrote the decision as ADR-0013 with one rule, R1. It is tagged with both layers, `token` and `http`. ADR-0012 R2 keeps `net/http` out of `internal/token/`, so `internal/token/verify` can't set the status 401 itself. In R1, `verify` returns an error with the reason code, and `internal/http` sets the 401. ADR-0013 links ADR-0012 under **Related ADRs** for that reason. Nothing in ADR-0012 needs to change. This change touches no layer path, so it needs neither trailer.

The record stays `Proposed` because two open points block acceptance:

- **O1:** Should `None` or `NONE` count as the algorithm `none`? I assumed only the lowercase `none` counts, as RFC 7515 implies.
- **O2:** Where does the response carry `TOKEN_ALG_NONE`? It could go in a field of the response body, in a response header, or only in the log. R1 has a placeholder for it until @example-security-architect answers.

Once both are settled and @example-security-architect approves, set the status to `Accepted` and add a `#### Date` heading with the acceptance date.

Since no test covers R1, the record has no **Confirmation** section. I suggest these tests:

- **In `internal/token/verify`:** one test with a token whose algorithm is `none`, and one with a token whose algorithm is `none` that is also expired. Both expect `TOKEN_ALG_NONE`.
- **In `internal/http`:** a test that expects status 401 and the reason code in the place O2 settles.

When the tests land, add their names under **Confirmation**. An accepted record allows that edit. A pull request that only adds tests and doesn't change the check needs neither trailer. Do you want me to draft an issue for these tests?
