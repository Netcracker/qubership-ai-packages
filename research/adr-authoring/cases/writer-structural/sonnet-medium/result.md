## Request 1

### File: docs/adr/0012-token-packages-without-http.md

````markdown
# Keep the token packages free of HTTP imports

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

The packages under `internal/token/` parse and verify tokens, and `internal/http/` holds the HTTP server. We plan a
command-line tool, `tokencheck`, that verifies tokens offline.

### Goals

- **G1**. Build `tokencheck` without the HTTP server.

## Decision

We will keep the packages under `internal/token/` independent of `net/http` and of the code under `internal/http/`.

### Terms

- **token package**: a Go package in `internal/token/` or in a directory below it, test files included.
- **imports**: a token package imports a package when a `.go` file of the token package has an import declaration for it.

### Rules

#### Imports of the token packages

- **R1** (`token`). No token package imports a package in `internal/http/` or in a directory below it.
- **R2** (`token`). No token package imports `net/http`.

### Confirmation

- **R1**: the depguard rule `token-no-http` in `.golangci.yml`, which CI runs through golangci-lint on every pull request.
- **R2**: the same depguard rule.

### Implementation notes

Adds no requirement. Return results and errors of the token domain from the token packages, and map them to HTTP
responses in `internal/http/`.

## Consequences

Negative:

- A token package cannot use `net/http` even where no server is involved, such as to call an HTTP endpoint (R2).
````

### File: docs/adr/README.md

````markdown
# Architecture decision records

Read this guide before you change code under the paths listed in [Layers](#layers).

## Layers

| Layer     | Role                               | Paths                                                        |
| --------- | ---------------------------------- | ------------------------------------------------------------ |
| `token`   | Parses and verifies tokens         | `internal/token/**`                                          |
| `http`    | HTTP server, middleware, handlers  | `internal/http/**`                                           |
| `command` | Entry points                       | `cmd/**`                                                     |
| `build`   | Dependencies, lint, and CI         | `go.mod`, `go.sum`, `.golangci.yml`, `.github/workflows/**`  |

A test beside its code belongs to the layer of that code. `docs/**` and `AGENTS.md` belong to no layer. If you add a
file that neither the table nor this list covers, add its path to one of them in the same change.

## Which records bind a change

- `Accepted` records bind.
- `Proposed`, `Rejected`, and `Superseded` records do not bind.

## What to read in a record

Read **Related ADRs**, **Terms**, **Rules**, **Confirmation**, and **Implementation notes**. If a record names one of its
own rules as replaced under **Related ADRs**, that rule does not apply, and the replacing rule governs instead. Anything
that no rule states is your choice.

A record without numbered rules states what the code must do in its **Decision** section.

## How to cite a rule

In code comments, documentation, and descriptions, write the record and the number, such as `ADR-0012 R1`. Give each
rule of a series its own address, such as `ADR-0012 R1 and ADR-0012 R2`, and do not write a range. Keep each address on
one line. The same form applies to other numbered elements, such as goals and open points.

## Trailers

A change to code that a binding record governs ends its commit message and its pull request description with these
trailers:

```text
Implements: ADR-0092 R6; ADR-0092 R8; ADR-0091 R54
Defers: ADR-0091 R38 to #208; ADR-0095 R2 to #215
```

The numbers in this example only show the form.

- `Implements` names the rules that the change brings. It claims every case of each rule it names.
- `Defers` names each rule that the change leaves out, with the issue or pull request that will bring it. If the change
  brings only some cases of a rule, name the rule under `Defers`, with the change that brings the rest.
- A `Defers` target must exist. If there is none yet, ask for an issue to be opened, and name it. Do not guess a number
  or write a placeholder. Without an issue, leave the rule out of the trailers, and state in the description that the
  rule waits for a change that has no issue yet.
- In a pull request with several commits, each commit carries the trailers for its own part, and the description carries
  them for the whole change. A checker reads the description.
- The trailers may name a rule of a `Proposed` record.
- A change that brings no rule and leaves none out, such as a refactoring that keeps every rule met, carries neither
  trailer.

## Checking a change

To check a change against the records, follow
[Checking a change](<URL of adr-authoring/SKILL.md at the version this repository uses>#checking-a-change) in the
`adr-authoring` skill.
````

### File: AGENTS.md

````markdown
# Agent instructions

- Run `go test ./...` and `golangci-lint run` before you commit.
- Write commit messages in Conventional Commits.

## Architecture decision records

The records in `docs/adr/` govern the code under the paths that [the reading guide](docs/adr/README.md) maps. Read the
guide before you change that code. End the commit message and the pull request description of such a change with the
`Implements:` and `Defers:` trailers, as the guide describes.
````

### Message to the user

I wrote ADR-0012, added the reading guide, and pointed `AGENTS.md` at it.

**Before you merge**

- **Guide link:** replace `<URL of adr-authoring/SKILL.md at the version this repository uses>` in `docs/adr/README.md`. I don't know the URL or the version.
- **Status:** the record is `Proposed`, so it doesn't bind changes yet. If @example-architect has already approved it, set `Accepted` and add a `#### Date` heading with the approval date.

**Please check**

- **depguard coverage:** I haven't seen `.golangci.yml`, so **Confirmation** relies on the meeting's statement that `token-no-http` checks both imports. Make sure it covers `_test.go` files, which I included in ADR-0012 R1 and ADR-0012 R2.
- **Indirect imports:** both rules, like depguard, cover direct imports only. A token package could import another package that imports `net/http` or `internal/http/`, and `tokencheck` would then build with it. Should the rules cover indirect imports too? That would need a different check, such as one based on `go list -deps`.

## Request 2

### File: docs/adr/0013-refuse-alg-none.md

````markdown
# Refuse tokens that name the algorithm `none`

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

In JSON Web Signature, the algorithm `none` marks a token that has no signature
([RFC 7518, section 3.6](https://www.rfc-editor.org/rfc/rfc7518#section-3.6)). Anyone can create or alter such a token.

## Decision

We will refuse every token whose header names the algorithm `none`.

### Rules

#### Token algorithm

- **R1** (`token`, `http`). The service refuses a token whose header `alg` value is `none`, in any letter case, with HTTP
  401 and the reason code `TOKEN_ALG_NONE`. The check sits in `internal/token/verify`.

### Implementation notes

Adds no requirement. Return an error that identifies this refusal from `internal/token/verify`, and map it to the status
and the reason code in `internal/http/`.

## Open points

- **O1.** Does R1 cover other spellings of `none`, such as `None` or `NONE`? R1 assumes that it does. The alternative is
  to cover only the exact value `none`. @example-security-architect decides. Affects R1.
````

### Message to the user

I wrote ADR-0013 as `Proposed`.

**Question for @example-security-architect (ADR-0013 O1):** should `None`, `NONE`, and other spellings also get `TOKEN_ALG_NONE`? I assumed yes, so that a change of letter case can't get around the check. ADR-0013 O1 blocks `Accepted` until it's answered. After that, remove the open point, set `Accepted`, and add the date.

**Test still missing:** no test covers ADR-0013 R1, so the record has no **Confirmation** section. I suggest a test that sends such a token through the HTTP server and checks both the 401 and `TOKEN_ALG_NONE`. Include the other spellings if the answer to ADR-0013 O1 is yes. Once the test exists, you can add it under **Confirmation**, even after the record is accepted.
