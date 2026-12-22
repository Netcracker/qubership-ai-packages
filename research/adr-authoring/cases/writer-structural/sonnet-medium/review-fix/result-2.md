## Request 1

### File: docs/adr/0012-token-packages-free-of-http-imports.md

````markdown
# Keep packages under `internal/token/` free of imports of `net/http` and `internal/http/`

## Status

Proposed

<!-- markdownlint-disable MD001 -->
#### Owner

@example-architect

#### Participants and approvers

Architect, @example-architect: approves R1 and the check under Confirmation.

#### Related ADRs

None
<!-- markdownlint-enable MD001 -->

## Context

`internal/token/` holds the packages that parse and verify a token, `internal/token/parse` and
`internal/token/verify`. `internal/http/` holds the HTTP server. The planned command-line tool `tokencheck` verifies
tokens offline, so it has to build without the HTTP server.

### Goals

- **G1**. Let `tokencheck` build without the HTTP server.

## Decision

We will keep every package under `internal/token/` free of imports of `net/http` and of packages under `internal/http/`.

### Terms

- **token package**: a Go package whose import path is `example/token-gate/internal/token` or lies below it. Its files
  include its `_test.go` files (O1).
- **HTTP package**: the package `net/http`, and every package whose import path is `example/token-gate/internal/http`
  or lies below it. Packages below `net/http`, such as `net/http/httptest`, are not HTTP packages (O2).

### Rules

#### Imports of the token packages

- **R1** (`token`). No Go file of a token package imports an HTTP package. A pull request that adds such an import
  fails CI.

### Confirmation

- **R1**: the depguard rule `token-no-http` in `.golangci.yml` reports an import of `net/http` and an import of a
  package under `internal/http/`. CI runs it through golangci-lint on every pull request.

### Implementation notes

Adds no requirement. Read the token from the request in `internal/http/`, pass the token packages plain values such as
a string, and map their errors to HTTP responses in `internal/http/`.

### Justification

`tokencheck` has to build without the HTTP server (G1). A token package that imports no HTTP package adds none to that
build (R1).

### Alternatives considered

- **A1. Let a token package import an HTTP package.** Rejected by R1: `tokencheck` would then build with the HTTP
  server (G1).

## Consequences

Negative:

- A token package cannot use `net/http` types such as `http.Header`. Code in `internal/http/` passes plain values to the
  token packages. In return, `tokencheck` builds without the server (G1).

## Open points

- **O1.** Does R1 apply to the `_test.go` files of a token package? The answers are yes, which the Terms assume, or no,
  so that a test may import `net/http`. @example-architect decides. The depguard setting for test files must match the
  answer. This affects R1.
- **O2.** Does R1 also cover the packages below `net/http`, such as `net/http/httptest` and `net/http/httputil`? The
  answers are no, which the Terms assume, or yes. @example-architect decides. This affects R1.
````

### File: docs/adr/README.md

````markdown
# Architecture decision records

Accepted records in this directory govern the code under the paths below. Read this guide before you change that code.

## Layers

Each rule of a record carries the layer of the code it constrains.

| Layer | Paths |
| --- | --- |
| `token` | `internal/token/`, with the tests beside its code |
| `http` | `internal/http/` |
| `entrypoint` | `cmd/token-gate/` |
| `build` | `go.mod`, `go.sum`, `.golangci.yml`, `.github/workflows/` |

These paths belong to no layer: `docs/adr/` and `AGENTS.md`. A change that adds a file that neither the layers nor this
list cover extends one of them.

## Which records bind a change

Records with the status `Accepted` bind a change. Records with the status `Proposed`, `Superseded`, or `Rejected` do
not.

## What to read in a record

When you write code under a record, read its **Terms**, **Rules**, **Confirmation**, and **Implementation notes**. A
rule states a requirement. Anything no rule states is your choice.

## Trailers

End the commit message and the pull request description of every change to code under the layers above with two
trailers:

```text
Implements: ADR-NNNN Rn, Rn; ADR-NNNN Rn
Defers: ADR-NNNN Rn to <issue or pull request number>
```

`Implements` names the rules the change brings. `Defers` names each rule the change leaves out, with the existing issue
or pull request that will bring it. A change that brings no rule and leaves none out carries neither trailer.

## Checking a change

The procedure is "Checking a change" in the `adr-authoring` skill. Link: TBD, the URL of the skill at the version this
repository pins.
````

### File: AGENTS.md

````markdown
# Agent instructions

- Run `go test ./...` and `golangci-lint run` before you commit.
- Write commit messages in Conventional Commits.
- Accepted records in `docs/adr/` govern the code under the paths that `docs/adr/README.md` maps to layers. Read that
  guide before you change such code. End the commit message and the pull request description with the `Implements:` and
  `Defers:` trailers that it describes.
````

### Message to the user

I wrote ADR-0012 as `Proposed`, so it has no Date heading yet. It cannot become `Accepted` until O1 and O2 are answered, both for @example-architect:

- **O1:** Does the rule apply to `_test.go` files in `internal/token/`? I assumed yes. The depguard setting for test files has to match the answer.
- **O2:** Do packages below `net/http`, such as `net/http/httptest`, count as HTTP packages? I assumed they don't. Say if the rule should cover them.

The README guide and the `AGENTS.md` paragraph follow from your request. The guide commits the team to ending every change to code under the mapped paths with `Implements:` and `Defers:` trailers.

Questions:

- What is the URL of the `adr-authoring` skill at the version you pin? The guide has `TBD` in its last section. I don't know how you consume the skill, so I did not invent a link.
- Should the layer map look different? I invented the layer names (`token`, `http`, `entrypoint`, `build`) from the paths you gave me.

Other points:

- This change touches only `docs/adr/` and `AGENTS.md`, which belong to no layer, so its commit message and pull request description need no trailers.
- Records 0001 to 0011 have no numbered rules, so a checker will list them as unchecked. I left them alone. Rewriting them would be a separate piece of work, and I would ask you before starting it.
- I did not write a rule for CI running the depguard rule. It is how the rule is checked, so it is named under **Confirmation**.
- The `tokencheck` tool needs no rules of its own yet.

## Request 2

### File: docs/adr/0013-refuse-none-algorithm-tokens.md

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

The service verifies the token of each request before policy evaluation. A token whose header names the algorithm
`none` declares that it carries no signature to verify. The security review decided how the service answers such a
token.

## Decision

We will refuse every request whose token header names the algorithm `none`, with HTTP status 401 and the reason code
`TOKEN_ALG_NONE`, and we will detect such a token in `internal/token/verify`.

### Terms

- **none token**: a token whose header has the parameter `alg` with the value `none` (O1). The value is matched
  exactly, so `None` and `NONE` do not make a none token (O2).

### Rules

#### Refusal of a none token

- **R1** (`token`, `http`). `internal/token/verify` detects each none token, and a request whose token is a none token
  is refused with HTTP status 401 and the reason code `TOKEN_ALG_NONE`.

### Justification

The service cannot check a signature that a none token does not have, so it refuses the request before policy
evaluation (R1).

### Alternatives considered

- **A1. Accept a none token.** Rejected by R1: nothing in the token authenticates it.

## Consequences

Negative:

- A token without a signature, such as a test fixture that names `none`, is refused in every environment.

## Open points

- **O1.** Are the tokens JWTs, with the algorithm in the header parameter `alg`? The Terms assume so.
  @example-security-architect decides. This affects R1.
- **O2.** Does a header value such as `None` or `NONE` also make a none token? The answers are no, which the Terms
  assume because JOSE compares algorithm names exactly, or yes. @example-security-architect decides. This affects R1.
````

### Message to the user

I wrote ADR-0013 as `Proposed`. O1 and O2 block acceptance, and @example-security-architect decides both:

- **O1:** I assumed the tokens are JWTs with the algorithm in the `alg` header parameter.
- **O2:** I assumed the match is exact, so `None` and `NONE` are not none tokens. Say if the rule should also cover those spellings.

Things you should check:

- **Layer tags:** R1 is tagged `token` and `http`. I could not read the code. If something other than the middleware in `internal/http/` produces the 401, change the second tag.
- **Where the reason code goes:** The sources don't say. If the service has a convention, such as a field in the JSON error body, tell me and I will state it in R1. I left it out rather than guess.
- **Reasons:** The Justification gives only the one reason that follows from the decision, and Alternatives gives only its inverse. The notes list no other reasons or alternatives, so the owner may want to add some.
- **Test:** No test covers R1, so **Confirmation** has no entry. I did not write a rule asking for a test. Add the test under `internal/token/verify` with the change that adds it. When the record is accepted, add the **Confirmation** entry, which an accepted record allows. Until then a checker judges R1 by reading the code. The change that adds the test should end with `Implements: ADR-0013 R1`.
- **HTTP import:** ADR-0012 R1 stops `internal/token/verify` from importing `net/http`. The package therefore has to return an error that carries `TOKEN_ALG_NONE`, and `internal/http/` maps it to the 401. The two records don't conflict, so I did not cite ADR-0012 here.

Only the new record changes, because the guide's layer map already covers these paths.
