## Request 1

### File: docs/adr/0012-token-packages-free-of-http.md

````markdown
# Keep the token packages free of imports of the HTTP server and `net/http`

## Status

Proposed

<!-- markdownlint-disable MD001 -->
#### Owner

@example-architect

#### Participants and approvers

- Architect, @example-architect: approves R1 and the check under **Confirmation**.
<!-- markdownlint-enable MD001 -->

## Context

The service checks the token of each request before policy evaluation. The packages `internal/token/parse` and
`internal/token/verify` hold that code. The team plans a command-line tool, `tokencheck`, that verifies tokens offline
and has to build without the HTTP server.

## Decision

We will keep every package under `internal/token/` free of imports of the HTTP server code and of `net/http`.

### Terms

- **token package**: a Go package whose directory is `internal/token/` or a directory below it.
- **HTTP package**: `net/http`, or a package whose import path is `example/token-gate/internal/http` or a path below it.

### Rules

#### Imports of the token packages

- **R1** (`token`). No `.go` file of a token package, test files included, imports an HTTP package.

### Confirmation

- **R1**: the depguard rule `token-no-http` in `.golangci.yml`, which golangci-lint runs in CI on every pull request,
  reports an import of an HTTP package in a token package.

### Justification

`tokencheck` has to build without the HTTP server, and a token package that imports an HTTP package brings the server
into that build (R1).

## Open points

- **O1.** Which imports does R1 cover? R1 assumes that test files count and that `net/http` means that exact import
  path, so `net/http/httptest` is allowed. The answers under consideration: keep both assumptions; leave test files
  out; treat every package below `net/http` as an HTTP package. @example-architect decides, and the answer must match
  the files and packages that `token-no-http` covers. It affects R1.
````

### File: docs/adr/README.md

````markdown
# Reading guide for the decision records

The records in this directory govern the code under the paths in the layer map. A record with numbered rules, such as
ADR-0012, can be checked against a change. Records 0001 to 0011 have no numbered rules, so a trailer cannot name them.

## Layers

| Layer | Role | Paths |
| --- | --- | --- |
| `token` | Parsing and verifying a token, with the tests beside the code | `internal/token/` |
| `http` | HTTP server, middleware, and handlers, with the tests beside the code | `internal/http/` |
| `cmd` | Service entry point | `cmd/token-gate/` |
| `build` | Dependencies, lint settings, and CI | `go.mod`, `go.sum`, `.golangci.yml`, `.github/workflows/` |

These paths belong to no layer: `docs/adr/` and `AGENTS.md`. A change that adds a file covered by neither the layers nor
this list extends one of them.

## Which records bind a change

Records with the status `Accepted` bind a change. Records with the status `Proposed`, `Superseded`, or `Rejected` do
not.

## What to read before you change code

Read the **Terms**, **Rules**, **Confirmation**, and **Implementation notes** of each binding record that has a rule in
a layer you change. Where no rule states a requirement, the choice is yours.

## Trailers

Every change to code under the paths in the layer map ends its commit message and its pull request description with
these trailers:

```text
Implements: ADR-0012 R1
Defers: ADR-0012 R1 to #<issue or pull request number>
```

- `Implements` names each rule the change brings in full.
- `Defers` names each rule the change leaves out, with the existing issue or pull request that will bring it.

A change that brings no rule and leaves none out, such as a refactoring, carries neither trailer. A pull request
description carries the trailers for the whole change, and each commit carries those of its own part.

## Checking a change

The procedure for checking a change against the rules is the section **Checking a change** of the `adr-authoring`
skill: <URL of the skill at the pinned version>.
````

### File: AGENTS.md

````markdown
# Agent instructions

- Run `go test ./...` and `golangci-lint run` before you commit.
- Write commit messages in Conventional Commits.
- The decision records in `docs/adr/` govern the code under the paths that `docs/adr/README.md` maps to layers. Read
  that guide before you change such code. End the commit message and the pull request description with the
  `Implements:` and `Defers:` trailers that the guide describes.
````

### Message to the user

I wrote ADR-0012 with status `Proposed`. It has no Date heading, because the record gets one when @example-architect approves it. Before then, O1 needs an answer.

The record has one rule, R1. It covers both imports in the decision: `internal/http` and `net/http`. Its check is the `token-no-http` depguard rule, which CI already runs. I wrote no rule about `tokencheck` itself, because it doesn't exist yet.

You agreed to a reading guide and the trailers, so I added `docs/adr/README.md` and a paragraph in `AGENTS.md`. This commits the team to ending every change under the mapped paths with `Implements:` and `Defers:`. This docs-only change carries neither trailer.

Questions:

1. **O1:** Does `token-no-http` lint test files, and should `net/http/httptest` count as an HTTP package? R1 assumes test files count and `net/http` means that exact path. @example-architect decides.
2. What is the URL and pinned version of the `adr-authoring` skill? The guide has the placeholder `<URL of the skill at the pinned version>`, because the repository doesn't commit the skill. Fill it in before merging.
3. I assumed the layer map from the paths you gave. `tokencheck` will need a path in it when it lands.

The guide notes that records 0001 to 0011 have no numbered rules, so trailers can't name them.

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

- Security architect, @example-security-architect: approves R1.
<!-- markdownlint-enable MD001 -->

## Context

The service checks the token of each request before policy evaluation. The algorithm `none` stands for a token that
carries no signature.

## Decision

We will refuse every request whose token has a header that names the algorithm `none`, with HTTP status 401 and the
reason code `TOKEN_ALG_NONE`.

### Terms

- **refuse**: the service answers the request with the HTTP status and the reason code that the rule names, before
  policy evaluation. Code in `internal/token/verify` meets a rule that says refuse by returning an error that carries
  the reason code.

### Rules

#### Tokens that name the algorithm `none`

- **R1** (`token`, `http`). The service refuses a request whose token has a header that names the algorithm `none`,
  compared without regard to letter case, with HTTP status 401 and the reason code `TOKEN_ALG_NONE`.

### Implementation notes

Adds no requirement. The check lives in `internal/token/verify`. The package returns an error that carries
`TOKEN_ALG_NONE`, and the HTTP layer maps that error to status 401.

### Justification

A token that names `none` declares that it carries no signature, so accepting it would let any caller forge a token
(R1).

## Consequences

Negative:

- No configuration accepts an unsigned token, because R1 has no exception.

## Open points

- **O1.** Does R1 cover the spellings `None` and `NONE`? R1 assumes that it does. The answers under consideration: any
  letter case; the exact string `none` only. @example-security-architect decides. It affects R1.
- **O2.** Where does the response carry the reason code `TOKEN_ALG_NONE`? R1 assumes that the response reports it the
  way the service reports the reason codes of its other refusals. @example-security-architect decides. It affects R1.
````

### Message to the user

I wrote ADR-0013 with status `Proposed` and no Date heading. It stays `Proposed` until @example-security-architect approves it and answers O1 and O2.

- **No test covers R1, so **Confirmation** is left out.** The record gains that section when a test lands, and an accepted record takes that addition. I suggest a test in `internal/token/verify` that sends a token whose header names `none`. It should assert the error that carries `TOKEN_ALG_NONE`. A second test through the HTTP layer should assert status 401 and the reason code. The change that adds them can carry `Implements: ADR-0013 R1` once the record is accepted. A `Proposed` rule may be named too.
- **O1:** I assumed `None` and `NONE` are refused too, because letter-case variants are a known way to bypass this check. Please confirm.
- **O2:** I don't know where the response reports the reason code, so R1 says only that it does. Where is it reported today, and should the record name that place?
- **Layer tags:** I tagged R1 `token` and `http` without seeing the code. The check sits in `internal/token/verify`, and the 401 comes from the HTTP layer. Tell me if the status is produced elsewhere.
- This change adds only a record under `docs/adr/`, so it carries no trailers.
