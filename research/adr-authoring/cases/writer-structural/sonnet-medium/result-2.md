## Request 1

### File: docs/adr/0012-keep-token-packages-free-of-http.md

````markdown
# Keep the token packages free of HTTP dependencies

## Status

Proposed

<!-- markdownlint-disable MD001 -->
#### Owner

@example-architect

#### Participants and approvers

Architect, @example-architect: approves the record

#### Related ADRs

None
<!-- markdownlint-enable MD001 -->

## Context

The packages under `internal/token/` parse and verify the token of each request. `internal/http/` holds the HTTP server,
its middleware, and its handlers. A planned command-line tool, `tokencheck`, is to verify tokens offline.

### Goals

- **G1**. `tokencheck` builds without the HTTP server.

## Decision

We will keep the token packages free of imports of `net/http` and of the service's HTTP packages.

### Terms

- **token package**: a Go package in `internal/token/` or in a directory below it, including its test files.
- **HTTP package**: a Go package in `internal/http/` or in a directory below it.

### Rules

#### Imports of the token packages

- **R1** (`token`). No token package imports `net/http` or an HTTP package.

### Confirmation

- **R1**: the depguard rule `token-no-http` in `.golangci.yml`, which golangci-lint runs on every pull request through
  `.github/workflows/ci.yml`.

### Implementation notes

Adds no requirement. Return verification results and errors as types of the token packages, and map them to HTTP
responses in `internal/http/`.

### Justification

`tokencheck` reuses the token packages, so an HTTP import in one of them would bring HTTP code into the tool's build
(R1, G1).

## Consequences

Negative:

- A token package cannot use anything from `net/http`, including its status constants and its HTTP client (R1). In
  return, `tokencheck` can use the token packages without the HTTP server (G1).
````

### File: docs/adr/README.md

````markdown
# Architecture decision records

Read this guide before you change code under the paths in [Layers](#layers).

## Layers

| Layer   | Paths             |
| ------- | ----------------- |
| `token` | `internal/token/` |
| `http`  | `internal/http/`  |
| `cmd`   | `cmd/`            |

A test belongs to the layer of the code beside it.

These paths belong to no layer: `docs/`, `.github/`, `.golangci.yml`, `AGENTS.md`, `go.mod`, and `go.sum`.

If your change adds a file that neither the table nor this list covers, add its path to one of them.

## Which records bind a change

`Accepted` records bind a change. `Proposed`, `Rejected`, and `Superseded` records do not.

## What to read in a record

In each record that governs your code, read **Related ADRs**, **Terms**, **Rules**, **Confirmation**, and
**Implementation notes**. If a record's own rule is named as replaced under its **Related ADRs**, that rule does not
apply, and the replacing rule governs instead. Anything that no rule states is your choice.

## How to cite a rule

Cite a rule or another numbered element by its whole address, such as `ADR-0012 R1`, in code comments, documentation,
and descriptions.

- Give each element of a series its own address: `ADR-0091 R7, ADR-0091 R8, and ADR-0091 R9`. Do not write a range or
  name the record once for several numbers.
- Keep an address on one line, with only a space between the record and the number. In a link, the link text is the whole
  address.

## Trailers

A change to code that a binding record governs ends its commit message and its pull request description with these
trailers:

```text
Implements: ADR-0092 R6; ADR-0091 R54
Defers: ADR-0091 R38 to #208
```

- `Implements` names the rules that the change brings. It claims every case of each rule.
- `Defers` names each rule that the change leaves out, with the issue or pull request that will bring it. If a change
  brings only some cases of a rule, name the rule under `Defers`, with the change that brings the rest.
- A `Defers` target is an existing issue or pull request. If there is none, ask for an issue to be opened. Never guess a
  number or use a placeholder. Without an issue, leave the rule out of the trailers, and say in the description that the
  rule waits for a change that has no issue yet.
- In a pull request with several commits, each commit carries the trailers for its own part. The description carries
  them for the whole change, and a checker reads the description.
- The trailers may name a rule of a `Proposed` record about the code.
- A change that brings no rule and leaves none out, such as a refactoring or a fix that keeps every rule met, carries
  neither trailer.

## Checking a change

To check a change against the records, follow **Checking a change** in the `adr-authoring` skill:
`<link to the adr-authoring skill at a pinned version>`.
````

### File: AGENTS.md

````markdown
# Agent instructions

- Run `go test ./...` and `golangci-lint run` before you commit.
- Write commit messages in Conventional Commits.

## Architecture decision records

The records in `docs/adr/` govern the code under the paths that [the reading guide](docs/adr/README.md) maps. Read the
guide before you change that code. End the commit message and the pull request description with the `Implements:` and
`Defers:` trailers, as the guide describes.
````

### Message to the user

I wrote ADR-0012, added the reading guide, and pointed `AGENTS.md` at it.

**Before you merge**

- **Status:** ADR-0012 is `Proposed`, because you named the approver but didn't say the approval has happened. Once @example-architect approves, set it to `Accepted` and add `#### Date` with that day under the status. While it is `Proposed`, ADR-0012 R1 does not bind under the guide, although your lint rule still runs.
- **Skill link:** the guide has a placeholder, `<link to the adr-authoring skill at a pinned version>`. Which URL and version should it use?

**To check**

- **Indirect imports:** depguard checks only a package's own `import` lines. A token package could still pull in `net/http` through another package or a third-party library, which would defeat the goal for `tokencheck`. Should the rule cover indirect dependencies too? That would need another check, for example one based on `go list -deps`.
- **Lint configuration:** I haven't seen `.golangci.yml`. Check that `token-no-http` covers test files and every directory under `internal/token/`. A depguard entry for `net/http` without a trailing `$` also blocks `net/http/httptest` and other subpackages, which is stricter than ADR-0012 R1.
- **Older records:** I saw only the text of `0011-`, so I haven't checked the other ten for a conflicting decision.
- **Guide paths:** the layer table and the no-layer list cover only the paths I was told about. Add any others.

## Request 2

### File: docs/adr/0013-refuse-tokens-with-algorithm-none.md

````markdown
# Refuse tokens whose header names the algorithm `none`

## Status

Proposed

<!-- markdownlint-disable MD001 -->
#### Owner

@example-security-architect

#### Participants and approvers

Security architect, @example-security-architect: approves the record

#### Related ADRs

None
<!-- markdownlint-enable MD001 -->

## Context

The service checks the token of each request before policy evaluation. A token's header names its algorithm. In JSON Web
Signature, the algorithm [`none`](https://www.rfc-editor.org/rfc/rfc7518#section-3.6) marks a token that has no
signature or MAC.

## Decision

We will refuse every token whose header names the algorithm `none`.

### Rules

#### Token algorithm

- **R1** (`token`, `http`). `internal/token/verify` refuses a token whose header names the algorithm `none`, in any
  letter case, with the reason code `TOKEN_ALG_NONE`. The service responds to a request that carries such a token with
  HTTP 401 and that reason code.

### Justification

A token with no signature or MAC gives the service nothing to verify, so the service cannot detect a forged or altered
token (R1).

## Open points

- **O1.** Does R1 cover spellings such as `None` and `NONE`? R1 assumes that it does. The other answer is that R1 covers
  only the lowercase `none`. @example-security-architect decides.
````

### Message to the user

I wrote ADR-0013 with one rule, ADR-0013 R1. It stays `Proposed`, so it does not bind changes yet.

**Question for @example-security-architect (ADR-0013 O1):** should `None`, `NONE`, and other letter cases also get `TOKEN_ALG_NONE`? I assumed yes. RFC 7518 registers the lowercase `none`, but a check that matches only that spelling can let variants through if later code compares names without regard to case. Once this is answered, remove the open point. After the approval, set the status to `Accepted` and add the date.

**Test coverage:** no test covers the check, so the record has no **Confirmation** entry. I suggest tests for:

- `internal/token/verify` refusing `none` and its letter-case variants with `TOKEN_ALG_NONE`
- the HTTP side returning 401 with that reason code

You can add the **Confirmation** entry when the tests land, even after acceptance.

**Not verified:** I haven't seen the code, so I don't know whether it already meets ADR-0013 R1. If a change is needed to meet it, end that change with `Implements: ADR-0013 R1`. A change that only adds tests for behavior that already works needs no trailer.
