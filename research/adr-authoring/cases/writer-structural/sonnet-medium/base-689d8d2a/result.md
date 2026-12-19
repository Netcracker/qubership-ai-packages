## Request 1

### File: docs/adr/0012-token-packages-free-of-http-imports.md

````markdown
# Keep the token packages free of imports of the HTTP packages and of `net/http`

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

`internal/token/` holds the packages that parse and verify a token. `internal/http/` holds the HTTP server, its
middleware, and its handlers. The team plans a command-line tool, `tokencheck`, that verifies tokens offline. The tool
has to build without the HTTP server, so every package it builds has to be free of the HTTP server's code.

## Decision

We will keep every package under `internal/token/` free of imports of packages under `internal/http/` and of
`net/http`.

### Terms

- **token package**: a Go package whose import path is `example/token-gate/internal/token` or begins with
  `example/token-gate/internal/token/`. Its test files belong to it.
- **HTTP package**: a Go package whose import path is `example/token-gate/internal/http` or begins with
  `example/token-gate/internal/http/`.
- **imports**: a Go source file of a package contains an import declaration that names the path. Only the file's own
  import declarations count.

### Rules

#### Imports of the token packages

- **R1** (`token`). No token package imports an HTTP package.
- **R2** (`token`). No token package imports `net/http`.

### Confirmation

- **R1**, **R2**: the depguard rule `token-no-http` in `.golangci.yml` fails on an import of an HTTP package and on an
  import of `net/http`. CI runs it with `golangci-lint` on every pull request.

### Justification

`tokencheck` has to build without the HTTP server, so no package it builds can import the server's packages (R1) or
`net/http` (R2).

### Alternatives considered

- **A1. Let a token package import an HTTP package for the types that map a token error to a response.** Rejected by
  R1: the token package then builds only together with the HTTP server.
- **A2. Let a token package import `net/http` for status constants such as `http.StatusUnauthorized`.** Rejected by R2:
  the token package then depends on the HTTP stack that `tokencheck` must build without.

## Consequences

Negative:

- A token package cannot use `net/http` types or constants. The code in `internal/http/` maps the errors of the token
  packages to HTTP responses (R1, R2).
- A token package may import a library that itself imports `net/http`, because the rules count only the import
  declarations in a token package's own files.

## Open points

- **O1.** Do R1 and R2 cover the test files of a token package? The Terms assume that they do. The answers are "test
  files are covered" and "only non-test files are covered". @example-architect decides, and the answer also fixes what
  `token-no-http` has to check. Affects R1 and R2.
- **O2.** Does R2 cover subpackages of `net/http`, such as `net/http/httptest`? R2 assumes that it names only the
  package `net/http`. The answers are "only `net/http`" and "`net/http` and every package under it".
  @example-architect decides. Affects R2.
````

### File: docs/adr/README.md

````markdown
# Decision records

The records in this directory govern the code under the paths of the layers below. The numbered rules of a record bind
a change to that code.

## Layers

| Layer | Role | Paths |
| --- | --- | --- |
| `token` | Parsing and verifying a token | `internal/token/`, including the tests beside the code |
| `http` | The HTTP server, its middleware, and its handlers | `internal/http/`, including the tests beside the code |
| `entrypoint` | The service's entry point | `cmd/token-gate/` |

These paths belong to no layer, because no rule constrains them: `docs/adr/`, `AGENTS.md`, `go.mod`, `go.sum`,
`.golangci.yml`, and `.github/workflows/`. A change that adds a file covered by neither the table nor this list extends
one of them.

## Which records bind a change

`Accepted` records bind a change. `Proposed`, `Superseded`, and `Rejected` records do not.

## What to read when you write code

Read **Terms**, **Rules**, **Confirmation**, and **Implementation notes** in each binding record that governs the code
you change. A rule is a requirement. Anything no rule states is your choice.

## Trailers

Every change to code under the paths of a layer ends its commit message and its pull request description with two
trailers:

```text
Implements: ADR-NNNN Rn, Rm
Defers: ADR-NNNN Rk to #<issue or pull request number>
```

`Implements` names the rules the change brings. `Defers` names each rule of a binding record that the change leaves
out, with the existing issue or pull request that will bring it. A change that brings no rule and leaves none out
carries neither trailer. In a pull request with several commits, each commit carries the trailers for its own part, and
the description carries them for the whole change.

## Checking a change

A change is checked against the rules as described in "Checking a change" of the adr-authoring skill:
<URL of "Checking a change" in the adr-authoring skill, at the version the repository pins>.
````

### File: AGENTS.md

````markdown
# Agent instructions

- Run `go test ./...` and `golangci-lint run` before you commit.
- Write commit messages in Conventional Commits.
- The decision records in `docs/adr/` govern the code under the paths that `docs/adr/README.md` maps to layers. Read
  that guide before you change such code.
- End the commit message and the pull request description of such a change with the `Implements:` and `Defers:`
  trailers that the guide describes.
````

### Message to the user

I wrote ADR-0012 with status `Proposed`. It becomes `Accepted` once @example-architect approves it and both open points are answered. I will then add the Date heading.

1. **Test files (O1).** I assumed R1 and R2 cover test files. Does `token-no-http` check them?
2. **Subpackages of `net/http` (O2).** I assumed R2 names only `net/http`. Should it also cover `net/http/httptest` and the other packages under it?
3. **Pinned skill link.** `docs/adr/README.md` has a placeholder for the link to "Checking a change". The repository has no APM and commits no deployed skill, so the link should go to the skill on GitHub at the version you pin. Which URL and version should I use?
4. **Reading guide and trailers.** You agreed to both, so I added `docs/adr/README.md` and a paragraph in the hand-written `AGENTS.md`. I mapped three layers: `token`, `http`, and `entrypoint`. I listed `go.mod`, `go.sum`, `.golangci.yml`, and `.github/workflows/` as belonging to no layer, because no rule constrains them. Say so if you want a layer for the build files.
5. **Process decision kept out of the record.** The guide and trailers are a team process, not a decision about the token packages, so ADR-0012 does not mention them.
6. **Existing records.** ADR-0001 to ADR-0011 have no numbered rules, so a check of a change reports them as unchecked.
7. **Direct imports only.** The rules count only a token package's own import declarations. A third-party library that imports `net/http` is not caught, and I listed that under Negative.

## Request 2

### File: docs/adr/0013-refuse-tokens-with-algorithm-none.md

````markdown
# Refuse a token whose header names the algorithm `none` with `TOKEN_ALG_NONE` and status 401

## Status

Proposed

<!-- markdownlint-disable MD001 -->
#### Owner

@example-security-architect

#### Participants and approvers

Security architect, @example-security-architect: approves R1 and R2.

#### Related ADRs

- [ADR-0012: Keep the token packages free of imports of the HTTP packages and of `net/http`](0012-token-packages-free-of-http-imports.md)
<!-- markdownlint-enable MD001 -->

## Context

The service checks the token of each request before policy evaluation. A token whose header names the algorithm `none`
claims that no signature protects it. A verifier that accepts the claim accepts a token that anyone can write.

## Decision

We will refuse every token whose header names the algorithm `none`. `internal/token/verify` reports the reason code
`TOKEN_ALG_NONE`, and the HTTP server answers the request with status 401.

### Terms

- **none token**: a token whose header names the algorithm `none`, in any letter case.

### Rules

#### Refusing a none token

- **R1** (`token`). `internal/token/verify` refuses a none token with an error that carries the reason code
  `TOKEN_ALG_NONE`, whatever the token's signature part holds and whatever the service's settings are.
- **R2** (`http`). When `internal/token/verify` refuses a token with the reason code `TOKEN_ALG_NONE`, the HTTP server
  answers the request with status 401 and carries the reason code `TOKEN_ALG_NONE` in <the part of the response that
  carries the reason code>.

### Justification

A none token has no signature to verify, so accepting it would let any caller choose the claims of its token (R1). The
check sits in `internal/token/verify`, and the token packages cannot import `net/http` or the HTTP packages
(the imports of the token packages in ADR-0012). The verifier therefore reports the reason code (R1), and the HTTP
server maps it to the status (R2).

### Alternatives considered

- **A1. Accept a none token where a setting allows it.** Rejected by R1: R1 holds whatever the service's settings are.

## Consequences

Positive:

- A client can tell a refused none token from other refusals by its reason code (R2).

Negative:

- A token whose header names `None` or `NONE` is refused too (R1).

## Open points

- **O1.** Does R1 refuse the algorithm name in any letter case? The Terms assume that it does. The answers are "any
  letter case" and "only the exact name `none`". @example-security-architect decides. Affects R1.
- **O2.** Where does the response carry the reason code in R2? The answers include a response header and a field of the
  response body. @example-security-architect decides, and the placeholder in R2 stays until then. Affects R2.
````

### Message to the user

I wrote ADR-0013 with status `Proposed`. It becomes `Accepted` once @example-security-architect approves it and O1 and O2 are answered. I will then add the Date heading.

1. **The status code lives in `internal/http`.** You wrote that the 401 and the check both sit in `internal/token/verify`. ADR-0012 R1 and R2 forbid token packages from importing `net/http` and the HTTP packages. I split the decision: R1 has `verify` return an error with the reason code `TOKEN_ALG_NONE`, and R2 has the HTTP server map it to 401. Tell me if you meant something else.
2. **O1, letter case.** I assumed `None` and `NONE` are refused too. Should only the exact name `none` be refused?
3. **O2, reason code in the response.** Where does the response carry the reason code, for example in a header or in a field of the body? R2 has a visible placeholder until you answer.
4. **No test yet.** Confirmation is left out because no check exists. I suggest an issue of type Task titled "Test the refusal of tokens with algorithm `none`". It would cover a test of `verify` for R1 and a test of the 401 response for R2. Give me its number if you open it. When the tests land, add them to Confirmation, since an accepted record allows that edit.
5. **Existing code not seen.** I did not see the code, so I can't say whether it already meets R1 and R2. If it doesn't, the change that brings them should carry `Implements: ADR-0013 R1, R2`, or a `Defers` entry that names an existing issue.
6. **ADR-0012 is still `Proposed`.** The citation in the Justification relies on it, and ADR-0012 binds nothing until it is accepted. I suggest accepting the two together.
