## Request 1

### File: docs/adr/0012-token-packages-without-http.md

````markdown
# Keep the packages under `internal/token/` free of imports of `internal/http/` and `net/http`

## Status

Proposed

<!-- markdownlint-disable MD001 -->
#### Owner

@example-architect

#### Participants and approvers

Architect, @example-architect: approves this record

#### Related ADRs

None
<!-- markdownlint-enable MD001 -->

## Context

The packages under `internal/token/` parse and verify tokens for the HTTP service. A planned command-line tool,
`tokencheck`, will verify tokens offline with the same packages, and it has to build without the HTTP server.

## Decision

We will keep the packages under `internal/token/` free of imports of the packages under `internal/http/` and of
`net/http`.

### Terms

- **token package**: a Go package whose files are in `internal/token/` or in a directory below it. Its `_test.go` files
  are part of it.
- **HTTP package**: a Go package whose files are in `internal/http/` or in a directory below it.
- **imports**: a package imports another package when an import declaration in one of its own Go files names that
  package.

### Rules

#### Imports of the token packages

- **R1** (`token`). No token package imports an HTTP package.
- **R2** (`token`). No token package imports the standard library package `net/http`.

### Confirmation

- **R1**: the depguard rule `token-no-http` in `.golangci.yml` reports an import of a package under `internal/http/`.
  `.github/workflows/ci.yml` runs golangci-lint on every pull request.
- **R2**: the same depguard rule reports an import of `net/http`.

### Implementation notes

Adds no requirement. Return Go errors and result types from the token packages, and map them to HTTP status codes in
`internal/http/`.

## Open points

- **O1.** Do R1 and R2 also forbid an indirect import, where a token package imports a library or another package that
  itself imports `net/http` or an HTTP package? The record assumes that they do not, because depguard checks only the
  import declarations of the files it reads. The answers under consideration are to cover direct imports only, or to
  cover indirect imports too, which needs a second check over the dependency graph. With direct imports only, a library
  can still bring `net/http` into the build of `tokencheck`. @example-architect decides. Affects R1 and R2.
````

### File: docs/adr/README.md

````markdown
# Reading guide for the decision records

The records in this directory govern the code under the paths in the layer table. Read the records that govern a file
before you change it.

## Layers

A rule names the layers it constrains in parentheses after its number, such as `(token)`.

| Layer | Role | Paths |
| --- | --- | --- |
| `token` | Parses and verifies tokens | `internal/token/` |
| `http` | HTTP server, middleware, and handlers | `internal/http/` |
| `command` | Entry points of the programs | `cmd/` |
| `build` | Dependencies, lint settings, and CI | `go.mod`, `go.sum`, `.golangci.yml`, `.github/workflows/` |

A test belongs to the layer of the code beside it.

These paths belong to no layer: `docs/adr/` and `AGENTS.md`.

A change that adds a file outside both the table and that list extends one of them. A file that a rule constrains
belongs to a layer.

## Which records bind a change

- A record with the status `Accepted` binds every change.
- A record with the status `Proposed`, `Rejected`, or `Superseded` binds nothing.
- A rule that its own record names as replaced under **Related ADRs** does not apply. The replacing rule governs
  instead.

## What to read before you write code

In each record that governs the code, read **Related ADRs**, **Terms**, **Rules**, **Confirmation**, and
**Implementation notes**. Anything that no rule states is your choice.

Some older records have no numbered rules. In those, read **Decision**.

## How to cite a rule

Cite a rule, or another numbered element of a record such as an open point, by its whole address: the record and the
number. The same form applies in code comments, documentation, commit messages, and pull request descriptions.

- One rule: `ADR-0012 R1`.
- Several rules: `ADR-0012 R1 and ADR-0012 R2`. Give each rule its own address, and do not write a range.
- Keep an address on one line, with one space between the record and the number. Where the citation is a link, the link
  text is the whole address.
- Inside the record that defines the rule, the number alone is enough, except under **Related ADRs**.
- Where a record has no numbers, cite the record, the section, and a short quote.

## Trailers

End the commit message and the pull request description of every change to code that a binding record governs with the
trailers that apply. In this example, the rules and the issue number only show the form:

```text
Implements: ADR-0012 R1
Defers: ADR-0012 R2 to #208
```

- `Implements` names the rules that the change brings, and it claims every case of each rule. Separate entries with a
  semicolon: `Implements: ADR-0012 R1; ADR-0012 R2`.
- `Defers` names each rule that the change leaves out, with the issue or pull request that will bring it. A change that
  brings only some cases of a rule names the rule under `Defers`, with the change that brings the rest.
- The target of `Defers` is an issue or a pull request that exists. Never write a guessed number or a placeholder.
  Where none exists, ask the user or the maintainers to open an issue for the rule. Without an issue, leave the rule out
  of the trailers, and state in the description which rules wait for a change that has no issue yet.
- In a pull request with several commits, each commit carries the trailers for its own part, and the description
  carries the trailers for the whole change.
- The trailers may also name a rule of a `Proposed` record about the code, because code can land before its record is
  accepted.
- A change that brings no rule and leaves none out, such as a refactoring or a fix that keeps every rule met, carries
  neither trailer.

## Checking a change

To check a change against the records, follow the section "Checking a change" of the `adr-authoring` skill:
`<URL of adr-authoring/SKILL.md on GitHub at a pinned version>`.
````

### File: AGENTS.md

````markdown
# Agent instructions

- Run `go test ./...` and `golangci-lint run` before you commit.
- Write commit messages in Conventional Commits.

The decision records in `docs/adr/` govern the code under the paths that [the reading guide](docs/adr/README.md) maps.
Read the guide before you change that code, and end the commit message and the pull request description with the
`Implements:` and `Defers:` trailers as the guide describes.
````

### Message to the user

I recorded the import decision as ADR-0012, added the reading guide in `docs/adr/README.md`, and pointed `AGENTS.md` at the guide. The guide commits the team to the `Implements:` and `Defers:` trailers, as agreed. The eleven existing records are unchanged.

I need three things from you:

1. **Should the ban also cover indirect imports?** ADR-0012 R1 and ADR-0012 R2 cover direct imports, which is what depguard checks. A library that itself imports `net/http` would pass and still end up in the `tokencheck` build. This is ADR-0012 O1, for @example-architect to decide.
2. **Has @example-architect already approved the record, and on what date?** I read your note as naming the approver, so the status is `Proposed` and there is no date. ADR-0012 binds no change until it is accepted. To accept it, settle ADR-0012 O1, set the status to `Accepted`, and add the `Date` heading.
3. **Which URL should the guide link to for checking a change?** I don't have the GitHub address of the `adr-authoring` skill or a version to pin. Replace the placeholder in the last line of the guide before you merge.

Please also check two things I could not see:

- **Test files:** the record counts `_test.go` files as part of each package. Check that `token-no-http` in `.golangci.yml` does not exclude them. If tests should be exempt, tell me and I'll change the term.
- **Other files:** the guide's layers cover only the paths you described. Any other file in the repository needs a place in the layer table or in the list of paths with no layer.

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

Security architect, @example-security-architect: approves this record

#### Related ADRs

None
<!-- markdownlint-enable MD001 -->

## Context

The header of a token names the algorithm that signed it. The value `none` means that the token has no signature, so
anyone can write such a token with any content.

## Decision

We will refuse every token whose header names the algorithm `none`, with a reason code of its own.

### Rules

#### Unsigned tokens

- **R1** (`token`, `http`). When the header of a request's token names the algorithm `none`, the service refuses the
  request with HTTP status 401 and the reason code `TOKEN_ALG_NONE`.

### Implementation notes

Adds no requirement. The check sits in `internal/token/verify`, which reports the refusal as a Go error. The code in
`internal/http/` maps that error to the status and the reason code.

## Open points

- **O1.** Does R1 also cover other capitalizations of the value, such as `None` or `NONE`? The record assumes that it
  covers only the exact value `none`. The answers under consideration are the exact value only, or every
  capitalization. @example-security-architect decides. Affects R1.
````

### Message to the user

I recorded the decision as ADR-0013. The reading guide and `AGENTS.md` already cover the code it governs, so they need no change.

I have two questions:

1. **Should `None`, `NONE`, and similar spellings get the same refusal?** ADR-0013 R1 assumes only the exact value `none`. This is ADR-0013 O1, for @example-security-architect to decide.
2. **Has @example-security-architect already approved the record, and on what date?** I read your note as naming the approver, so the status is `Proposed` and there is no date. ADR-0013 binds no change until it is accepted. To accept it, settle ADR-0013 O1, set the status to `Accepted`, and add the `Date` heading.

Two points to know when you review it:

- **No test yet:** the record has no **Confirmation** section, because nothing checks ADR-0013 R1. When a test lands, add the section and name the test there. That edit is allowed even after the record is accepted. The test should cover both the 401 status and the reason code.
- **Where the check sits:** ADR-0013 R1 is tagged with both `token` and `http`, because the check is in `internal/token/verify` and the HTTP response comes from `internal/http/`. The exact package is in the implementation notes, so moving the check would not break a rule. If the security review meant the location to be binding, tell me and I'll make it a rule.

The change that brings the check ends its commit message and pull request description with `Implements: ADR-0013 R1`. It can do so while the record is still `Proposed`.
