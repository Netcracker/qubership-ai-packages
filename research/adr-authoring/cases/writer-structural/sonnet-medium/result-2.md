## Request 1

### File: docs/adr/0012-token-packages-no-http.md

````markdown
# Keep the token packages free of `net/http` and `internal/http` imports

## Status

Proposed

<!-- markdownlint-disable MD001 -->
#### Owner

@example-architect

#### Participants and approvers

Architect: @example-architect, approves the record

#### Related ADRs

None
<!-- markdownlint-enable MD001 -->

## Context

The packages under `internal/token/` parse and verify tokens, and `internal/http/` holds the HTTP server, its
middleware, and its handlers. The team plans a command-line tool, `tokencheck`, that verifies tokens offline. The Go
standard library package `net/http` contains an HTTP client and an HTTP server.

### Goals

- **G1**. Let `tokencheck` verify tokens offline and build without the HTTP server.

## Decision

We will keep the token packages free of imports of `net/http` and of the service's HTTP packages.

### Terms

- **token package**: a Go package in a directory under `internal/token/`, including its test files.
- **HTTP package**: a Go package in `internal/http/` or in a directory under it.

### Rules

#### Imports of the token packages

- **R1** (`token`). No token package imports an HTTP package.
- **R2** (`token`). No token package imports `net/http`.

### Confirmation

- **R1**: the depguard rule `token-no-http` in `.golangci.yml`, which golangci-lint runs on every pull request through
  `.github/workflows/ci.yml`.
- **R2**: the same depguard rule.

### Implementation notes

Adds no requirement. Return Go values and errors from the token packages, and map them to HTTP responses in
`internal/http/`.

## Consequences

Negative:

- Code that needs a type from `net/http`, such as `http.Request`, has to live outside the token packages and pass them
  plain values (R2).
- R1 and R2 cover direct imports. A token package that imports a third package, which in turn imports an HTTP package,
  meets both rules, although `tokencheck` would then build with that HTTP package (G1).
````

### File: docs/adr/README.md

````markdown
# Architecture decision records

Read this guide before you change code under a path that the layers table lists.

## Layers

| Layer | Role | Paths |
| --- | --- | --- |
| `token` | Parses and verifies tokens | `internal/token/**` |
| `http` | HTTP server, middleware, and handlers | `internal/http/**` |
| `command` | Program entry points | `cmd/**` |
| `build` | Module, lint, and CI settings | `go.mod`, `go.sum`, `.golangci.yml`, `.github/workflows/**` |

A test belongs to the layer of the code beside it. These paths belong to no layer: `docs/adr/**` and `AGENTS.md`.

If your change adds a file that neither the table nor this list covers, add its path to one of them.

## Which records bind a change

`Accepted` records bind. `Proposed`, `Rejected`, and `Superseded` records do not.

## What to read in a record

In each record that governs your code, read **Related ADRs**, **Terms**, **Rules**, **Confirmation**, and
**Implementation notes**. If a record names one of its own rules as replaced under **Related ADRs**, that rule does not
apply, and the replacing rule governs instead. Anything that no rule states is your choice.

Records `0001` to `0011` have no numbered rules. For those records, read the **Decision** section and follow it.

## How to cite a rule

In code comments, documentation, and descriptions, cite a rule by the record and the rule number, such as
`ADR-0012 R1`. Cite other numbered elements the same way, such as `ADR-0012 G1`.

Give each rule its own address: `ADR-0012 R1 and ADR-0012 R2`. Do not write a range or name the record once for several
numbers. Keep each address on one line.

## Trailers

A change to code that a binding record governs ends its commit message and its pull request description with these
trailers:

```text
Implements: ADR-0012 R1
Defers: ADR-0012 R2 to #208
```

The rule numbers and `#208` only illustrate the format.

- `Implements` names the rules that the change brings. It claims every case of each rule.
- `Defers` names each rule that the change leaves out, and the issue or pull request that will bring it.
- If a change brings only some cases of a rule, name the rule under `Defers`, with the change that brings the rest.
- A `Defers` target must exist. If there is none, ask the user to open an issue for the rule, and name that issue. Never
  guess a number or write a placeholder.
- Without an issue, leave the rule out of the trailers, and say in the pull request description which rules wait for a
  change that has no issue yet.
- In a pull request with several commits, each commit carries the trailers for its own part. The description carries
  them for the whole change, and the checker reads the description.
- The trailers may name a rule of a `Proposed` record about the code, because code often lands before its record is
  accepted.
- A change that brings no rule and leaves none out, such as a refactoring or a fix that keeps every rule met, carries
  neither trailer.

## How to check a change

Follow **Checking a change** in the `adr-authoring` skill: `<link to the skill at the version this repository uses>`.
````

### File: AGENTS.md

````markdown
# Agent instructions

- Run `go test ./...` and `golangci-lint run` before you commit.
- Write commit messages in Conventional Commits.

## Architecture decision records

The records in `docs/adr/` govern the code under the paths that `docs/adr/README.md` maps. Read that guide before you
change that code. End the commit message and the pull request description of such a change with the `Implements:` and
`Defers:` trailers, as the guide describes.
````

### Message to the user

I added ADR-0012, a reading guide in `docs/adr/README.md`, and a short paragraph in `AGENTS.md` that points to the guide.

Before you merge:

- **Has @example-architect approved the record?** It is `Proposed`, so ADR-0012 R1 and ADR-0012 R2 do not bind under the guide yet, although CI still runs depguard. If it is approved, set the status to `Accepted` and add a `#### Date` heading with the approval date.
- **Fill in the skill link** at the end of the guide. I don't have its URL or the version you use.
- **Check `token-no-http`.** I haven't seen `.golangci.yml`. I read both rules as covering test files, and ADR-0012 R2 as covering `net/http` itself, not subpackages such as `net/http/httptest`. Is that what you meant, and does the depguard rule match?
- **Check the layers table.** I mapped only the paths I know about. Add any other files or directories in the repository.

**Do indirect imports matter?** ADR-0012 R1 and ADR-0012 R2 cover direct imports only, so they do not guarantee that `tokencheck` builds without the HTTP server. If you need that guarantee, the team should decide on a rule over all dependencies, with a check such as one based on `go list -deps`.

## Request 2

### File: docs/adr/0013-refuse-alg-none.md

````markdown
# Refuse a token whose header names the algorithm `none`

## Status

Proposed

<!-- markdownlint-disable MD001 -->
#### Owner

@example-security-architect

#### Participants and approvers

Security architect: @example-security-architect, approves the record

#### Related ADRs

None
<!-- markdownlint-enable MD001 -->

## Context

The service checks the token of each request before policy evaluation. In JSON Web Signature, the algorithm `none` marks
a token that carries no signature ([RFC 7518, section 3.6](https://www.rfc-editor.org/rfc/rfc7518#section-3.6)). A
security review considered how the service treats such a token.

## Decision

We will refuse a token whose header names the algorithm `none`.

### Rules

#### Token verification

- **R1** (`token`, `http`). `internal/token/verify` refuses a token whose header names the algorithm `none` with the
  reason code `TOKEN_ALG_NONE`, and the service rejects the request that carries the token with HTTP 401 and that reason
  code.

### Implementation notes

Adds no requirement. Return the refusal from `internal/token/verify` as an error that carries the reason code, and map it
to the HTTP response in `internal/http/`.

## Open points

- **O1.** Does R1 cover other letter cases, such as `None` or `NONE`? The record assumes that R1 covers only the exact
  value `none`. The answers are the exact value only, or any letter case. @example-security-architect decides. Affects
  R1.
````

### Message to the user

I added ADR-0013 as `Proposed`.

**Should `None`, `NONE`, and other letter cases also get `TOKEN_ALG_NONE`?** I assumed only the exact value `none`. This question blocks acceptance. Whichever you choose, check that `internal/token/verify` refuses the other spellings, because accepting one would let an unsigned token through.

- **No test yet:** the record therefore has no **Confirmation** section. I suggest a test in `internal/token/verify` for the reason code and one in `internal/http` for the 401 response. Add them under **Confirmation** once they exist.
- **Code not checked:** I haven't seen the code, so I don't know whether the check already works as ADR-0013 R1 states. The change that adds or completes it ends with `Implements: ADR-0013 R1`.
- **Token format:** I assumed your tokens are JWTs when I cited RFC 7518. If they are not, remove that sentence from **Context**.
- **Approval:** once O1 is settled and @example-security-architect approves, remove **Open points**, set the status to `Accepted`, and add the date.
- **Earlier records:** I did not see records `0001` to `0010`. Check that none of them says something different about this case.
