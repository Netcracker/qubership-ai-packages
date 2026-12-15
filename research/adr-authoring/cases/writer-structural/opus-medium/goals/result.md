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

- Architect, @example-architect: approves R1 and R2.

#### Related ADRs

None
<!-- markdownlint-enable MD001 -->

## Context

The service checks the token of each request before policy evaluation. The packages `internal/token/parse` and
`internal/token/verify` parse and verify the token. The HTTP server, its middleware, and its handlers sit under
`internal/http/`.

The team plans a command-line tool, `tokencheck`, that verifies tokens offline with the token packages. A Go binary
contains every package that its packages import, directly or indirectly. If a token package imports the HTTP server or
`net/http`, `tokencheck` contains them too.

### Goals

- **G1**. Build `tokencheck` without the HTTP server.

## Decision

We will keep every package under `internal/token/` free of imports of the packages under `internal/http/` and of
`net/http`.

### Terms

- **token package**: a Go package whose directory is `internal/token/` or a directory below it.
- **imports**: a Go file in the package's directory, `_test.go` files included, names the other package in an import
  declaration.

### Rules

#### Imports of the token packages

- **R1** (`token`). No token package imports `example/token-gate/internal/http` or a package whose import path starts
  with `example/token-gate/internal/http/`.
- **R2** (`token`). No token package imports `net/http`.

### Confirmation

- **R1**: the depguard rule `token-no-http` in `.golangci.yml` reports an import of a package under `internal/http/` in
  a token package. golangci-lint runs it in `.github/workflows/ci.yml` on every pull request.
- **R2**: the same depguard rule reports an import of `net/http` in a token package.

### Implementation notes

Adds no requirement. Where a token package has to tell the HTTP layer how to answer a request, it returns an error or a
result type of its own, and `internal/http` maps that value to a status code.

### Justification

`tokencheck` will import the token packages. An import of `internal/http` in a token package would put the HTTP server
into the `tokencheck` binary (R1, G1). `net/http` holds the HTTP server of the standard library, so an import of it has
the same effect (R2, G1). The depguard rule checks both imports on every pull request, so a change that adds one fails
before it merges (R1, R2).

### Alternatives considered

- **A1. Let a token package import `internal/http` or `net/http`, and accept the HTTP server in the `tokencheck`
  binary.** Rejected by R1 and R2: `tokencheck` has to build without the HTTP server (G1).

## Consequences

Negative:

- A token package cannot use the types and constants of `net/http`, such as `http.Header` or `http.StatusUnauthorized`
  (R2). A status code is chosen in `internal/http`.

## Open points

- **O1.** Do R1 and R2 also forbid indirect imports? An example is a token package that imports `net/http/httptest` or a
  third-party library, which then imports `net/http`. The record is written for direct imports, which the depguard rule
  checks. The other answer forbids indirect imports too, and needs another check, such as a test over the output of
  `go list -deps`. An indirect import puts `net/http` into the `tokencheck` binary as well. @example-architect decides.
  Affects R1 and R2.
- **O2.** Do `_test.go` files count as imports? The record counts them. The other answer counts only the files that a
  build of the package compiles, so a test could use `net/http/httptest`. Test files do not enter the `tokencheck`
  binary. @example-architect decides. Affects R1 and R2.
````

### File: docs/adr/README.md

````markdown
# Architecture decision records

This directory holds the architecture decision records of `token-gate`. Read this guide before you change code that the
records govern.

## Layers

A rule names the layer it constrains, such as `(token)`. Each layer maps to these paths:

| Layer | Role | Paths |
| --- | --- | --- |
| `token` | Parses and verifies tokens | `internal/token/` |
| `http` | Runs the HTTP server, its middleware, and its handlers | `internal/http/` |
| `cmd` | Holds the entry points of the binaries | `cmd/` |
| `build` | Defines the module, the lint settings, and CI | `go.mod`, `go.sum`, `.golangci.yml`, `.github/` |

A test beside its code belongs to the layer of that code.

These paths belong to no layer: `docs/` and `AGENTS.md`.

A change that adds a file that neither the table nor that list covers adds the file's path to one of them in the same
change.

## Which records bind a change

`Accepted` records bind a change. `Proposed`, `Superseded`, and `Rejected` records do not.

Records 0001 to 0011 have no numbered rules, so the trailers never name them.

## What to read before you change code

In each record that governs the code, read **Terms**, **Rules**, **Confirmation**, and **Implementation notes**.
Anything that no rule states is your choice.

## Trailers

A change to a file under a layer ends its commit message and its pull request description with two trailers:

```text
Implements: ADR-0012 R1, R2
Defers: ADR-0013 R2 to #<issue>
```

- `Implements` names the rules that the change brings in full.
- `Defers` names each rule that the change leaves out, with the existing issue or pull request that will bring it. Where
  no issue exists yet, open one first.

A change that brings only some cases of a rule names the rule under `Defers`. A change that brings no rule and leaves
none out, such as a refactoring, carries neither trailer. In a pull request with several commits, each commit carries
the trailers of its own part, and the description carries them for the whole change.

## Checking a change

A reviewer checks a change against the rules as
[Checking a change](<URL of the "Checking a change" section of the adr-authoring skill, at a pinned version>)
describes.
````

### File: AGENTS.md

````markdown
# Agent instructions

- Run `go test ./...` and `golangci-lint run` before you commit.
- Write commit messages in Conventional Commits.

The architecture decision records in `docs/adr/` govern the code under the paths that `docs/adr/README.md` maps to
layers. Read that guide before you change such code. End the commit message and the pull request description of such a
change with the `Implements:` and `Defers:` trailers that the guide describes.
````

### Message to the user

I wrote ADR-0012, added the reading guide in `docs/adr/README.md`, and added a paragraph to `AGENTS.md` that points agents at the guide and the trailers.

**ADR-0012 is `Proposed`.** Two open points block acceptance. Once @example-architect signs off and both are settled, set it to `Accepted` and add the `#### Date` heading.

- **O1:** Should R1 and R2 forbid only direct imports, or indirect ones too? An example of an indirect import is `net/http/httptest` or a library that pulls in `net/http`. The depguard rule `token-no-http` checks only direct imports. Indirect imports would still put `net/http` into `tokencheck`.
- **O2:** Should `_test.go` files count? A test in `internal/token/verify` that uses `net/http/httptest` breaks R2 as written. I also couldn't see whether `token-no-http` checks test files. Can you confirm how its `files` setting is configured?

**Guide link:** The guide's link to "Checking a change" is a visible placeholder. The repository doesn't use APM and pins no version of the adr-authoring skill. What URL and version should the guide link to?

## Request 2

### File: docs/adr/0013-refuse-alg-none-tokens.md

````markdown
# Refuse tokens whose header names the algorithm `none`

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

The service checks the token of each request before policy evaluation, and `internal/token/verify` verifies the token.
The planned command-line tool `tokencheck` verifies tokens offline with the same packages.

RFC 7518, section 3.6, defines the `alg` value `none` for an Unsecured JWS, which carries no signature. A token whose
header names `none` therefore carries nothing that shows who issued it.

## Decision

We will refuse every token whose header names the algorithm `none`. The server answers such a request with HTTP 401 and
the reason code `TOKEN_ALG_NONE`.

### Terms

- **names the algorithm `none`**: the `alg` parameter in the token's header is the string `none`, compared byte for
  byte.

### Rules

#### Verification

- **R1** (`token`). Verification in `internal/token/verify` fails for a token whose header names the algorithm `none`.
  It fails with an error that a caller can tell apart from every other verification failure.

#### Answer to the request

- **R2** (`http`). The server answers a request whose token names the algorithm `none` with HTTP 401 and the reason
  code `TOKEN_ALG_NONE`, also where the token fails other checks. The server does not pass that request to policy
  evaluation.

### Implementation notes

Adds no requirement. Check `alg` before the signature and the claims. Return a sentinel error, such as
`verify.ErrAlgNone`, that callers match with `errors.Is`. In `internal/http`, map that error to HTTP 401 and
`TOKEN_ALG_NONE`.

### Justification

A token that names `none` has no signature, so if the service accepted it, anyone could forge a token (R1, R2). The
check in `internal/token/verify` refuses such a token for every caller of that package, the HTTP server and `tokencheck`
alike (R1). HTTP 401 is the answer to a request whose credentials do not authenticate it. A reason code of its own lets
a client or an operator tell an unsigned token apart from other refusals (R2). The other checks would read the claims of
a token that nobody signed, so `TOKEN_ALG_NONE` is reported even where those checks fail too (R2).

### Alternatives considered

- **A1. Refuse `none` in the HTTP middleware alone.** Rejected by R1: `tokencheck` would then accept such a token.

## Consequences

Negative:

- A test or a local setup cannot send an unsigned token to the service or to `tokencheck`. It has to sign its tokens
  with a key that verification accepts (R1, R2).

## Open points

- **O1.** Do spellings that differ from `none` only in case, such as `None` or `NONE`, name the algorithm `none`? The
  record compares byte for byte, because RFC 7515 treats `alg` values as case-sensitive. Under that answer, the rest of
  verification decides how it refuses `None`. The other answer compares without regard to case, so `None` also gets
  `TOKEN_ALG_NONE`. @example-security-architect decides. Affects R1 and R2.
- **O2.** Which reason code does a token get when it names `none` and also fails another check, such as expiry? The
  record answers `TOKEN_ALG_NONE`. The other answer is the reason code of the other check.
  @example-security-architect decides. Affects R1 and R2.
````

### Message to the user

I wrote ADR-0013 from the security review. The guide in `docs/adr/README.md` already maps both layers it uses, `token` and `http`, so neither the guide nor `AGENTS.md` changes.

**ADR-0013 is `Proposed`.** Two open points block acceptance. Once @example-security-architect signs off and both are settled, set it to `Accepted` and add the `#### Date` heading.

- **O1:** Should `None`, `NONE`, and other case variants count as `none`? I wrote an exact, case-sensitive match. Attackers often try those spellings, so please confirm that the rest of verification refuses them.
- **O2:** Should `TOKEN_ALG_NONE` win when the token also fails another check, such as expiry? I wrote that it does.

**No Confirmation section yet.** No test covers the rules, so the record has no **Confirmation** section. Two tests would cover them:
- One in `internal/token/verify` for R1.
- One HTTP test in `internal/http` for R2 that checks the 401 status, the reason code, and that policy evaluation isn't reached.

When those tests land, the record can gain **Confirmation** entries, even after it is accepted.

**Checks I couldn't make:**
- Rule R2 relies on the service's existing way of returning reason codes. I couldn't see where that is, such as a response body field or a header.
- I couldn't read records 0001 to 0010. If any of them decides how the service answers a refused token, let me know so I can check it against R2.
