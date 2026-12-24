## Request 1

### File: docs/adr/0012-token-packages-without-http.md

````markdown
# Keep the token packages free of imports of the HTTP server and `net/http`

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

The packages that parse and verify a token are part of a service that also contains an HTTP server. We plan a
command-line tool, `tokencheck`, that verifies tokens offline.

### Goals

- **G1**. Let `tokencheck` verify tokens and build without the HTTP server.

## Decision

We will keep every package under `internal/token/` free of imports of the packages under `internal/http/` and of
`net/http`.

### Terms

- **token package**: a Go package whose directory is under `internal/token/`, its test files included.
- **imports**: a package imports another package when one of its Go files names that package in an import declaration.

### Rules

#### Imports of the token packages

- **R1** (`token`). No token package imports a package whose directory is under `internal/http/`.
- **R2** (`token`). No token package imports `net/http`.

### Confirmation

- **R1**: the depguard rule `token-no-http` in `.golangci.yml`, which `.github/workflows/ci.yml` runs through
  golangci-lint on every pull request.
- **R2**: the same depguard rule.

## Open points

- **O1.** Do R1 and R2 also forbid an indirect import, where a token package imports a package that itself imports
  `net/http` or a package under `internal/http/`? The rules assume that they cover direct imports only, which is what
  depguard checks. An indirect import would still bring the HTTP code into `tokencheck` (G1), and forbidding it needs a
  check of the whole dependency graph. @example-architect decides. Affects R1 and R2.
````

### File: docs/adr/README.md

````markdown
# Architecture decision records

The records in this directory govern the code of this repository. Before you change code under a path that
[Layers](#layers) maps, read the records that govern it.

## Layers

Each rule names in parentheses the layer it constrains, such as `token`.

| Layer | Role | Paths |
| --- | --- | --- |
| `token` | Parses and verifies tokens | `internal/token/` |
| `http` | Serves HTTP: the server, its middleware, and its handlers | `internal/http/` |
| `cmd` | Entry points of the programs | `cmd/` |
| `build` | Go module, lint settings, and CI | `go.mod`, `go.sum`, `.golangci.yml`, `.github/workflows/` |

A test belongs to the layer of the code beside it.

`docs/adr/` and `AGENTS.md` belong to no layer. A path stays on this list only while no rule constrains it.

A change that adds a file covered by neither the table nor this list extends one of them.

## Which records bind a change

- An `Accepted` record binds every change to the code it governs.
- A `Proposed`, `Rejected`, or `Superseded` record does not bind.
- A rule that its own record names as replaced under **Related ADRs** does not apply. The rule that replaces it governs
  instead.

## What to read

In each record that governs the code you change, read **Related ADRs**, **Terms**, **Rules**, **Confirmation**, and
**Implementation notes**. Anything that no rule states is your choice.

Some older records have no numbered rules. In those, read **Decision**, and follow it. The trailers cannot name such a
record, because they name rules by number.

## How to cite a rule

In code comments, documentation, commit messages, and pull request descriptions, cite a rule by its whole address, the
record and the number: `ADR-0012 R1`. Cite other numbered elements the same way, such as the open point `ADR-0012 O1`.

- Give each rule its own address: `ADR-0012 R1 and ADR-0012 R2`. Do not write a range or name the record once for
  several numbers.
- Keep an address on one line. Break a wrapped line before the address, not inside it.

Inside the record that defines a rule, the number alone is enough, except under **Related ADRs**.

## Trailers

End the commit message and the pull request description of every change to code that the records govern with the
trailers that apply. In this example, the record and issue numbers are illustrative:

```text
Implements: ADR-0092 R6; ADR-0091 R54
Defers: ADR-0091 R38 to #208
```

- `Implements` names the rules the change brings, and claims every case of each rule.
- `Defers` names each rule the change leaves out, with the issue or pull request that will bring it. A change that
  brings only some cases of a rule names the rule here.
- A `Defers` target is an issue or a pull request that exists, never a placeholder. Where none exists, ask the user to
  open an issue. Without one, leave the rule out of the trailers and say in the pull request description that it waits
  for a change that has no issue yet.
- In a pull request with several commits, each commit carries the trailers of its own part, and the description carries
  the trailers of the whole change.
- A change that brings no rule and leaves none out, such as a refactoring, carries neither trailer.

## Checking a change

To check a change against the records, follow **Checking a change** in the `adr-authoring` skill.
````

### File: AGENTS.md

````markdown
# Agent instructions

- Run `go test ./...` and `golangci-lint run` before you commit.
- Write commit messages in Conventional Commits.

## Architecture decision records

The records in `docs/adr/` govern the code under the paths that `docs/adr/README.md` maps. Read that guide before you
change this code. End the commit message and the pull request description with the `Implements:` and `Defers:` trailers,
as the guide describes.
````

### Message to the user

I recorded the import decision as ADR-0012, added the reading guide in `docs/adr/README.md`, and pointed `AGENTS.md` at the guide. The agreement on the guide and the trailers is in those two files, not in ADR-0012, because it is separate from the import decision.

ADR-0012 is `Proposed`, so its rules do not bind changes yet. To accept it, @example-architect needs to sign off and settle the first question below. Then set the status to `Accepted` and add a `#### Date` heading with the acceptance date.

Questions:

1. **Should the rules also forbid indirect imports (ADR-0012 O1)?** I assumed direct imports only, because that is what depguard checks. A token package could still reach `net/http` through another package, and `tokencheck` would then include it. Closing that gap needs a second check, such as a test over the output of `go list -deps`.
2. **Does `token-no-http` cover test files?** ADR-0012 R1 and ADR-0012 R2 include them, but I have not seen `.golangci.yml`. If it skips them, either extend the depguard rule or tell me to exclude tests from the record.
3. **Which URL and version of the `adr-authoring` skill should the guide link to?** The guide names the skill's **Checking a change** section without a link, because the repository has no copy of the skill and I don't have its address.

The eleven existing records have no numbered rules, so the trailers cannot name them. The guide tells readers to follow their **Decision** section.

This change needs no trailers itself: it adds no code and leaves no rule out.

## Request 2

### File: docs/adr/0013-refuse-alg-none.md

````markdown
# Refuse tokens whose header names the algorithm `none`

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

[RFC 7518, section 3.6](https://www.rfc-editor.org/rfc/rfc7518#section-3.6) defines the algorithm `none` for content
with no signature or message authentication code. Anyone can write such a token with any claims, and nothing in it shows
who issued it.

## Decision

We will refuse every token whose header names the algorithm `none`, with HTTP 401 and a reason code of its own.

### Terms

- **token header**: the header that is part of the token itself, not a header of the HTTP request.

### Rules

#### Tokens without a signature

- **R1** (`token`, `http`). When the token header of a request's token names the algorithm `none`,
  `internal/token/verify` rejects the token with the reason code `TOKEN_ALG_NONE`, and the HTTP server refuses the
  request with status 401 and that reason code.

### Implementation notes

Adds no requirement. Return an error that carries the reason code from `internal/token/verify`, and map that error to
status 401 in `internal/http/`.

## Open points

- **O1.** Does R1 also cover other spellings of the name, such as `None` or `NONE`? The rule assumes the exact value
  `none`. The alternative is to compare the name without regard to case, so that every spelling gets `TOKEN_ALG_NONE`.
  @example-security-architect decides. Affects R1.
- **O2.** Where does the HTTP server report the reason code: in the response body, in a response header, or only in the
  log? @example-security-architect decides. Affects R1.
````

### Message to the user

I recorded the decision as ADR-0013. It has one rule, ADR-0013 R1, which covers both the check in `internal/token/verify` and the 401 response from the HTTP server. The guide and `AGENTS.md` need no change, because the guide already maps both paths.

The record is `Proposed`, so it does not bind changes yet. To accept it, @example-security-architect needs to sign off and settle the first two questions below. Then set the status to `Accepted` and add a `#### Date` heading with the acceptance date.

Questions:

1. **Should other spellings, such as `None` or `NONE`, also get `TOKEN_ALG_NONE` (ADR-0013 O1)?** I assumed only the exact value `none`. If any code in the token path compares algorithm names without regard to case, an exact check could let those spellings through.
2. **Where does the client or operator see the reason code (ADR-0013 O2)?** It could be in the response body, in a response header, or only in the log.
3. **Does the service accept any such tokens today?** If so, I would add to the record that those callers start getting a 401.

No test covers the rule yet, so the record has no **Confirmation** section. When a test lands, add an entry there that names it. That edit is allowed even after the record is accepted. The test should cover both the reason code from `internal/token/verify` and the 401 response.

This change adds only the record, so it needs no trailers. If the check is not in the code yet, the change that brings all of it ends with `Implements: ADR-0013 R1`.
