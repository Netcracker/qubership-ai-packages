## Request 1

### File: docs/adr/0012-token-packages-no-http-imports.md

````markdown
# Keep the token packages free of imports of `internal/http` and `net/http`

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

The service checks the token of each request before policy evaluation. The packages that parse and verify a token are
under `internal/token/`, and the HTTP server, its middleware, and its handlers are under `internal/http/`. The team
plans a command-line tool, `tokencheck`, that verifies tokens offline and has to build without the HTTP server.

### Goals

- **G1**. Let `tokencheck` build without the HTTP server.

## Decision

We will not let any package under `internal/token/` import a package under `internal/http/` or the package `net/http`.

### Terms

- **token package**: a Go package whose directory is `internal/token/` or a directory below it.

### Rules

#### Imports of the token packages

- **R1** (`token`). No token package imports a package whose import path is under
  `example/token-gate/internal/http/`.
- **R2** (`token`). No token package imports `net/http`.

### Confirmation

- **R1**, **R2**: the depguard rule `token-no-http` in `.golangci.yml` checks both. CI runs it through golangci-lint on
  every pull request.

### Justification

A Go build compiles every package that the built package imports. A token package that imported `internal/http` or
`net/http` would make `tokencheck` depend on HTTP code (G1, R1, R2).

## Consequences

Negative:

- A token package cannot use `net/http` types or constants. Code that needs them belongs in `internal/http/`. In
  return, `tokencheck` builds without the HTTP server (G1).

## Open points

- **O1.** Do R2 and R1 reach beyond direct imports in non-test files? The question has two parts. First, whether R2
  also forbids the subpackages of `net/http`, such as `net/http/httptest`. Second, whether R1 and R2 cover `_test.go`
  files. The answers under consideration are "both covered" and "only `net/http` itself, in non-test files". The
  architect, @example-architect, decides, starting from how `token-no-http` is configured today. It affects R1 and R2.
````

### File: docs/adr/README.md

````markdown
# Decision records

The records in this directory are architecture decision records. Records `0001-` to `0011-` have no numbered rules, so
a check reports them as unchecked. Later records number their rules `R1`, `R2`, and so on.

## Layers

Each layer names the code that a rule constrains. A test beside its code belongs to the layer of that code.

| Layer | Role | Paths |
| --- | --- | --- |
| `token` | Parse and verify a token | `internal/token/` |
| `http` | HTTP server, middleware, and handlers | `internal/http/` |
| `entrypoint` | Start of the service | `cmd/token-gate/` |
| `build` | Dependencies, lint settings, and CI | `go.mod`, `go.sum`, `.golangci.yml`, `.github/workflows/ci.yml` |

These paths belong to no layer: `docs/adr/` and `AGENTS.md`. A change that adds a file that neither the table nor this
list covers extends one of them.

## Which records bind a change

`Accepted` records bind a change. `Proposed`, `Superseded`, and `Rejected` records do not.

## What to read before you change code

Before you change code under a path in the table, read **Terms**, **Rules**, **Confirmation**, and **Implementation
notes** in each binding record whose rules sit in the layer of that path. Anything that no rule states is your choice.

## Trailers

The commit message and the pull request description of every change to code under a path in the table end with two
trailers:

```text
Implements: ADR-NNNN Rn, Rn; ADR-NNNN Rn
Defers: ADR-NNNN Rn to #NNN; ADR-NNNN Rn to #NNN
```

- `Implements` names each rule that the change brings. It claims every case of the rule.
- `Defers` names each rule that the change leaves out, with the existing issue or pull request that will bring it.
- A change that brings no rule and leaves none out carries neither trailer.

In a pull request with several commits, each commit carries the trailers of its own part, and the description carries
them for the whole change.

## Checking a change

The procedure for checking a change against these records is the section "Checking a change" of the `adr-authoring`
skill: <URL of the skill at the version this repository pins>.
````

### File: AGENTS.md

````markdown
# Agent instructions

- Run `go test ./...` and `golangci-lint run` before you commit.
- Write commit messages in Conventional Commits.
- The decision records in `docs/adr/` govern the code under the paths that `docs/adr/README.md` maps to layers. Read
  that guide before you change such code. End the commit message and the pull request description of the change with
  the `Implements:` and `Defers:` trailers that the guide describes.
````

### Message to the user

I wrote ADR-0012 with status `Proposed`, and I added the reading guide and the paragraph in `AGENTS.md`. You asked for the guide and the trailers, so I didn't ask first. `AGENTS.md` is written by hand and the repository doesn't use APM, so there is no `apm compile` step.

Questions:

1. What is the URL of the `adr-authoring` skill at the version you pin? The guide has the placeholder `<URL of the skill at the version this repository pins>` for the link to "Checking a change". Fill it in before you merge.
2. Open point O1 in the record is for @example-architect. Does R2 also forbid `net/http` subpackages such as `net/http/httptest`? Do R1 and R2 cover `_test.go` files? Please check how `token-no-http` is configured in `.golangci.yml`. I couldn't see it.
3. Once the architect approves, set the status to `Accepted` and add the `#### Date` heading with the acceptance date. O1 must be settled first.

- **Layers:** The layer map in the guide (`token`, `http`, `entrypoint`, `build`) is my reading of your repository layout. Please check it. `tokencheck` has no path yet, so it isn't mapped. Add its path to the table when the code lands.
- **Trailers:** This change touches only `docs/adr/` and `AGENTS.md`, which belong to no layer. It needs no `Implements:` or `Defers:` trailers.
- **Existing records:** Records 0001 to 0011 have no numbered rules, so a check reports them as unchecked. I did not rewrite them. A rewrite would be a separate piece of work, and I'd ask you before starting it.

## Request 2

### File: docs/adr/0013-refuse-token-with-algorithm-none.md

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

- [ADR-0012: Keep the token packages free of imports of `internal/http` and `net/http`](0012-token-packages-no-http-imports.md)
<!-- markdownlint-enable MD001 -->

## Context

The service verifies the token of each request before policy evaluation. A token whose header names the algorithm
`none` carries no signature to verify. The security review found that the service must not accept such a token.

## Decision

We will refuse every token whose header names the algorithm `none`, with HTTP 401 and the reason code
`TOKEN_ALG_NONE`. The check sits in `internal/token/verify`.

### Terms

- **none token**: a token whose header names the algorithm with the exact string `none`. O1 asks whether other
  spellings count.

### Rules

#### Refusal of a none token

- **R1** (`token`, `http`). The service refuses a request whose token is a none token with HTTP status 401 and the
  reason code `TOKEN_ALG_NONE`. The decision to refuse is made in `internal/token/verify`.

### Implementation notes

Adds no requirement. The import restriction of ADR-0012 R2 keeps `net/http` out of `internal/token/verify`. The package
can return a refusal that carries the reason code `TOKEN_ALG_NONE`, and the code under `internal/http/` can map that
refusal to status 401.

### Justification

A none token names an algorithm that carries no signature, so the service has nothing to verify and must refuse it
(R1). The decision stays in the package that verifies tokens (R1).

## Consequences

Negative:

- R1 has no exception, so no caller can present an unsigned token, including for testing.

## Open points

- **O1.** Does a header that names `None` or `NONE` make a none token? The answers under consideration are "only the
  exact string `none`" and "any capitalization". The security architect, @example-security-architect, decides. It
  affects the none token term and R1.
- **O2.** How does the response carry the reason code `TOKEN_ALG_NONE`? I assume it uses the same carrier as the
  service's other reason codes. The security architect, @example-security-architect, confirms or names another
  carrier. It affects R1.
````

### Message to the user

I wrote ADR-0013 with status `Proposed`. It takes the next number after ADR-0012, which merged with Request 1. It has no Date heading yet. After @example-security-architect approves it and both open points are closed, set the status to `Accepted` and add the Date heading.

- **Open points:** O1 asks whether `None` and `NONE` count as the algorithm `none`. O2 asks how the response carries the reason code `TOKEN_ALG_NONE`. I assumed it uses the same carrier as the service's other reason codes.
- **R1 and ADR-0012:** R1 has two layer tags, `token` and `http`. `internal/token/verify` makes the decision, and the 401 is sent from the HTTP side. ADR-0012 R2 keeps `net/http` out of `internal/token/`, so `verify` can't set the status itself. The implementation note says so. I added no exception to ADR-0012.
- **Existing records:** I couldn't read records 0001 to 0011. The repository facts say they have no numbered rules, so I found no rule that conflicts with R1.
- **Confirmation:** There is no test yet, so the record has no Confirmation section. Please add two tests. One goes in `internal/token/verify` and checks that a none token is refused with `TOKEN_ALG_NONE`. The other goes under `internal/http/` and checks the 401 response. Add the Confirmation entries once the tests land.
- **Trailers:** The change that brings R1 should end with `Implements: ADR-0013 R1`. If the tests come in a separate change, that change carries the same trailer. If the code lands first, the first change can carry `Defers: ADR-0013 R1 to #<issue>`. Please open that issue so I don't have to guess its number.
