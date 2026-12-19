## Request 1

### File: docs/adr/0012-token-packages-free-of-http.md

````markdown
# Keep the packages under `internal/token/` free of `internal/http/` and `net/http`

## Status

Proposed

<!-- markdownlint-disable MD001 -->
#### Owner

@example-architect

#### Participants and approvers

Architect, @example-architect: approves the decision

#### Related ADRs

None
<!-- markdownlint-enable MD001 -->

## Context

The service checks the token of each request before policy evaluation. The packages that parse and verify a token sit
under `internal/token/`. The HTTP server, its middleware, and its handlers sit under `internal/http/`.

A command-line tool, `tokencheck`, is planned. It will verify tokens offline, so it has to build without the HTTP
server.

The depguard rule `token-no-http` in `.golangci.yml` reports an import of `internal/http/` or of `net/http` from a
package under `internal/token/`. CI already runs it on every pull request.

### Goals

- **G1**. `tokencheck` builds without the HTTP server.

## Decision

We will keep every package under `internal/token/` free of imports from `internal/http/` and from `net/http`.

### Terms

- **token package**: a Go package whose import path is `example/token-gate/internal/token` or below it.
- **import**: an import declaration in a `.go` file of a token package, a test file included. A package that a token
  package reaches only through another package is not imported by it (O1, O2).

### Rules

#### Imports of the token packages

- **R1** (`token`). No `.go` file of a token package imports a package whose import path is
  `example/token-gate/internal/http` or below it, or imports `net/http`.

### Confirmation

- **R1**: the golangci-lint step of `.github/workflows/ci.yml` runs the depguard rule `token-no-http` of
  `.golangci.yml` on every pull request. It fails on an import of either target.

### Implementation notes

Adds no requirement. A token package that has to report a result to the HTTP layer returns a value or an error of its
own type, and `internal/http` maps it to a status code or a response. `tokencheck` can then import
`internal/token/parse` and `internal/token/verify` without the HTTP server.

### Justification

R1 keeps the HTTP server out of the imports of the token packages, so `tokencheck` builds without it (G1).

### Alternatives considered

- **A1. Let a token package import `net/http` or a package of `internal/http/` for status codes or request types.**
  Rejected by R1: `tokencheck` would then build with HTTP code (G1).

## Consequences

Negative:

- A token package cannot use `net/http` types such as `http.Header` or `http.StatusUnauthorized` (R1).
  `internal/http` maps the results of the token packages to HTTP instead. In return, `tokencheck` builds without the
  HTTP server (G1).

## Open points

- **O1.** Does R1 cover test files, and does `net/http` include its subpackages, such as `net/http/httptest`? R1 and
  the term **import** assume that test files count and that `net/http` means that one package. The alternatives are
  that test files are exempt, or that every package under `net/http` is forbidden. @example-architect decides. It
  affects R1.
- **O2.** Does R1 also cover a token package that depends on a package outside `internal/token/` which itself imports
  `internal/http/` or `net/http`? R1 covers direct imports only. The alternative is to forbid the dependency through
  another package as well, which G1 needs in full. @example-architect decides. It affects R1.
````

### File: docs/adr/README.md

````markdown
# Architecture decision records

The records in this directory govern the code under the paths that the layers below map. A change to such code is
checked against the numbered rules of the records that bind it.

## Layers

| Layer | Role | Paths |
| --- | --- | --- |
| `token` | Packages that parse and verify a token, with the tests beside them | `internal/token/` |
| `http` | The HTTP server, its middleware, and its handlers | `internal/http/` |

These paths belong to no layer: `cmd/token-gate/`, `go.mod`, `go.sum`, `.github/`, `.golangci.yml`, `docs/adr/`, and
`AGENTS.md`. A change that adds a file covered by neither the layers nor this list extends one of them.

## Which records bind a change

`Accepted` records bind a change. `Proposed`, `Superseded`, and `Rejected` records do not.

Records `0001` to `0011` have no numbered rules, so a check reports them as unchecked.

## What to read

When you write code under a record, read its **Terms**, **Rules**, **Confirmation**, and **Implementation notes**.
Anything that no rule states is your choice.

## Trailers

A change to code under a layer ends its commit message and its pull request description with two trailers:

```text
Implements: ADR-NNNN Rn, Rn
Defers: ADR-NNNN Rn to #<issue or pull request>
```

`Implements` names the rules the change brings, and claims every case of each. `Defers` names each rule that the
change leaves out, with the existing issue or pull request that will bring it. A change that brings no rule and leaves
none out, such as a refactoring, carries neither trailer. A pull request with several commits gives each commit the
trailers of its own part, and the description carries them for the whole change.

## Checking a change

The procedure is in the section "Checking a change" of the adr-authoring skill:
`<URL of SKILL.md at the version this repository pins>`.
````

### File: AGENTS.md

````markdown
# Agent instructions

- Run `go test ./...` and `golangci-lint run` before you commit.
- Write commit messages in Conventional Commits.
- The records in `docs/adr/` govern the code under the paths that `docs/adr/README.md` maps to layers. Read that guide
  before you change such code.
- End the commit message and the pull request description of such a change with the `Implements:` and `Defers:`
  trailers that the guide describes.
````

### Message to the user

I wrote ADR-0012 as `Proposed`. It has two open points, and both need @example-architect.

1. O1: do test files count, and does `net/http` include `net/http/httptest`? I assumed that test files count and that `net/http` means that one package.
2. O2: should R1 also forbid reaching `internal/http/` or `net/http` through another package? I assumed direct imports only, which is what depguard sees.

Once the architect approves and both points are closed, set the status to `Accepted` and add a `#### Date` heading with the acceptance date.

You asked for a reading guide and for the trailers, so I added `docs/adr/README.md` and two bullets to `AGENTS.md`. Every change to code under `internal/token/` or `internal/http/` now has to end its commit message and its pull request description with `Implements:` and `Defers:`.

Questions for you:

- Which URL, at which pinned version, should the guide link to for "Checking a change"? The repository doesn't use APM, so there is no deployed copy to link to. I left a visible placeholder in the guide, and it must be filled in before the merge.
- Should `cmd/token-gate/`, `go.mod`, `.golangci.yml`, and `.github/` stay outside every layer? I put them there because no rule constrains them yet.

Records `0001` to `0011` have no numbered rules, so a check will report them as unchecked.

This change touches no layer, so it carries no trailers. The depguard rule `token-no-http` already exists, so I made no code or configuration change. I couldn't see the code, so I did not check whether a token package already imports a forbidden package.

## Request 2

### File: docs/adr/0013-refuse-token-algorithm-none.md

````markdown
# Refuse a token whose header names the algorithm `none` with HTTP 401 and `TOKEN_ALG_NONE`

## Status

Proposed

<!-- markdownlint-disable MD001 -->
#### Owner

@example-security-architect

#### Participants and approvers

Security architect, @example-security-architect: approves the decision

#### Related ADRs

None
<!-- markdownlint-enable MD001 -->

## Context

The service checks the token of each request before policy evaluation, and `internal/token/verify` holds the
verification. A token whose header names the algorithm `none` claims to need no signature, so it gives the service
nothing to verify. The security review decided that the service refuses such a token.

## Decision

We will refuse every token whose header names the algorithm `none` with HTTP 401 and the reason code
`TOKEN_ALG_NONE`, and `internal/token/verify` makes that check.

### Rules

#### Tokens that name the algorithm `none`

- **R1** (`token`, `http`). A request whose token header names the algorithm `none`, spelled exactly `none`, is refused
  with HTTP 401 and the reason code `TOKEN_ALG_NONE`, whatever else the token contains. `internal/token/verify` detects
  the token, and the HTTP server sends the response.

### Implementation notes

Adds no requirement. `internal/token/verify` returns an error of its own type that carries the reason code
`TOKEN_ALG_NONE`. The middleware in `internal/http` turns that error into the 401 response.

### Justification

A token that names `none` has no signature to verify (Context), so R1 refuses it in every installation and for every
other content of the token.

### Alternatives considered

- **A1. Accept a token that names `none` where a setting allows it.** Rejected by R1: the refusal holds in every
  installation, so no setting turns it off.

## Consequences

Negative:

- No installation can accept an unsigned token, a development or test installation included (R1). A setup that needs
  tokens has to sign them.

## Open points

- **O1.** Does R1 also cover other spellings of the algorithm, such as `None` and `NONE`? R1 assumes that only the
  exact spelling `none` is refused. The alternative is to refuse every spelling that differs from `none` only in letter
  case. @example-security-architect decides. It affects R1.
- **O2.** How does the response carry the reason code `TOKEN_ALG_NONE`: in the body, in a header, or in another way?
  R1 assumes the way the service already reports the reason code of any other refused token. @example-security-architect
  decides, or whoever owns the response format. It affects R1.
- **O3.** Which reason code does the response carry when a token names `none` and also fails another check, such as
  expiry? R1 assumes `TOKEN_ALG_NONE` always, because it applies "whatever else the token contains". The alternative is
  the code of the first check that fails. @example-security-architect decides. It affects R1.
````

### Message to the user

I wrote ADR-0013 as `Proposed`, with three open points for @example-security-architect: other spellings of `none` (O1), how the response carries the reason code (O2), and which code wins when a token fails another check too (O3). Once the approver signs off and those points are closed, set the status to `Accepted` and add a `#### Date` heading with the acceptance date.

- **No test yet.** A rule that has no check gets no **Confirmation** entry, so the record has no Confirmation section. Please open an issue for the test, for example a Task titled "Add a test that a token naming the algorithm `none` is refused with HTTP 401 and `TOKEN_ALG_NONE`", and send me its number. I can't guess a number. When the test lands, add its name to a new **Confirmation** entry for R1. The pull request that brings R1 can then name `Defers` for nothing, or you can name the issue there if the test waits.
- **One rule, two layers.** R1 carries both `token` and `http` because verify cannot import `net/http`, so the HTTP server has to send the 401. This assumes that both parts arrive in one change. If they arrive separately, I would split R1 in two.
- **Does the code already do this?** I couldn't see the code. If the check already exists in `internal/token/verify`, the change that adds this record is documentation only and carries no trailers. A later code change that brings or fixes R1 should end with `Implements: ADR-0013 R1`.
- **A1.** The sources named no rejected options, so I wrote A1 from the reach of R1. Replace it if the review considered other options.
- **N1.** The Negative consequence, that test installations cannot accept unsigned tokens, follows from R1 holding everywhere. Remove it if the review made an exception that I don't know of.
