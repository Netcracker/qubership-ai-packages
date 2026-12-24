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

Architect, @example-architect: approves this decision

#### Related ADRs

None
<!-- markdownlint-enable MD001 -->

## Context

The packages under `internal/token/` parse and verify a token, and `internal/http/` holds the HTTP server. We plan a
command-line tool, `tokencheck`, that will verify tokens offline. It has to build without the HTTP server.

## Decision

We will keep every package under `internal/token/` free of imports of the packages under `internal/http/` and of
`net/http`.

### Terms

- **token package**: a Go package whose directory is under `internal/token/`.
- **imports**: a package imports another package when an import declaration in one of its Go files, `_test.go` files
  included, names that package.

### Rules

#### Imports of the token packages

- **R1** (`token`). No token package imports a package under `internal/http/`.
- **R2** (`token`). No token package imports `net/http`.

### Confirmation

- **R1**: the depguard rule `token-no-http` in `.golangci.yml`, which golangci-lint runs in CI on every pull request,
  reports an import of a package under `internal/http/`.
- **R2**: the same depguard rule reports an import of `net/http`.

### Implementation notes

Adds no requirement. Return Go values and errors from the token packages, and map them to HTTP responses in
`internal/http/`.

## Consequences

Negative:

- `net/http` holds Go's HTTP client as well as its server, so a token package cannot use that client to fetch a
  verification key (R2). Its caller has to supply the key. In return, `tokencheck` can use the token packages without
  the HTTP server.

## Open points

- **O1.** Do R1 and R2 also forbid an indirect import, where a token package imports a package that itself imports
  `net/http` or a package under `internal/http/`? An example is `net/http/httptest`, which imports `net/http`. The
  answers are direct imports only, as the term **imports** assumes, or indirect imports too. @example-architect decides.
  Affects R1 and R2.
- **O2.** Do R1 and R2 apply to `_test.go` files, which are not part of a `tokencheck` build? The answers are yes, as
  the term **imports** assumes, or no. @example-architect decides. Affects R1 and R2.
````

### File: docs/adr/README.md

````markdown
# Architecture decision records

Read this guide before you change code under a path that the layer table maps.

## Layers

A rule names in parentheses the layer it constrains, such as (`token`).

| Layer | Role | Paths |
| --- | --- | --- |
| `token` | Parses and verifies a token | `internal/token/` |
| `http` | HTTP server, middleware, and handlers | `internal/http/` |
| `entrypoint` | Starts the service | `cmd/token-gate/` |

A test belongs to the layer of the code beside it.

These paths belong to no layer, because no rule constrains them: `docs/adr/`, `AGENTS.md`, `go.mod`, `go.sum`,
`.golangci.yml`, and `.github/workflows/`. A change that adds a rule about one of them moves it into a layer.

A change that adds a file that neither the table nor this list covers extends one of them.

## Which records bind a change

- A rule of an `Accepted` record binds, unless its own record names it as replaced under **Related ADRs**.
- `Proposed`, `Rejected`, and `Superseded` records bind nothing.

## What to read before you write code

In each record that governs the code, read **Related ADRs**, **Terms**, **Rules**, **Confirmation**, and
**Implementation notes**.

- A rule that its own record names as replaced under **Related ADRs** does not apply. The replacing rule governs instead.
- Anything that no rule states is your choice.
- The records `0001-` to `0011-` have no numbered rules. Read their **Decision** section instead.

## How to cite a rule

Cite a rule by its whole address, the record and the number: `ADR-0012 R1`. Use this form in code comments,
documentation, commit messages, and pull request descriptions, so that a search for the address finds every citation.

- Give each rule its own address: `ADR-0012 R1 and ADR-0012 R2`. Write neither a range nor one record name for several
  numbers.
- Keep an address on one line, with only a space between the record and the number.
- Cite any other numbered element the same way, such as the open point `ADR-0012 O1`.
- Inside the record that defines the rule, `R1` is enough, except under **Related ADRs**.

## Trailers

A change to code under a path in the layer table names the rules it brings and the rules it leaves out. Put two trailers
at the end of the commit message and of the pull request description. The numbers in this example are illustrative:

```text
Implements: ADR-0092 R6; ADR-0091 R54
Defers: ADR-0091 R38 to #208
```

- `Implements` names each rule that the change brings, and claims every case of that rule.
- `Defers` names each rule that the change leaves out, with the issue or pull request that will bring it. A change that
  brings only some cases of a rule names the rule here, with the change that brings the rest.
- A `Defers` target is an issue or a pull request that exists. Where none exists, ask the maintainers to open an issue.
  Without an issue, leave the rule out of the trailers, and say in the description that the rule waits for a change that
  has no issue yet.
- In a pull request with several commits, each commit carries the trailers of its own part, and the description carries
  the trailers of the whole change. A checker reads the description.
- The trailers may name a rule of a `Proposed` record about the code, because code often lands before its record is
  accepted.
- A change that brings no rule and leaves none out carries neither trailer. Examples are a refactoring and a fix that
  keeps every rule met.

## Checking a change

To check a change against the records, follow the section "Checking a change" of the `adr-authoring` skill.
````

### File: AGENTS.md

````markdown
# Agent instructions

- Run `go test ./...` and `golangci-lint run` before you commit.
- Write commit messages in Conventional Commits.

The records in `docs/adr/` govern the code under the paths that [their reading guide](docs/adr/README.md) maps. Read the
guide before you change that code. End the commit message and the pull request description with the `Implements:` and
`Defers:` trailers, as the guide describes.
````

### Message to the user

I recorded the import decision as ADR-0012, added the reading guide in `docs/adr/README.md`, and pointed `AGENTS.md` at the guide. I haven't run anything or seen `.golangci.yml`; what the record says about `token-no-http` comes from your notes.

ADR-0012 is `Proposed`, so it binds nothing yet. Your notes name @example-architect as the approver, but give no approval date, and two questions are open:

1. **Do the rules forbid indirect imports too (ADR-0012 O1)?** I assumed direct imports only, because depguard checks only those. With that reading, a token package could still pull in `net/http` through another package, and `tokencheck` would then build with it. If you want indirect imports forbidden, CI needs another check, such as one over the output of `go list -deps`.
2. **Do the rules apply to `_test.go` files (ADR-0012 O2)?** I assumed they do. Does `token-no-http` cover test files today?

Once @example-architect has answered both and approved, update the terms if needed, remove the open points, set the status to `Accepted`, and add the `Date` heading.

I also need one link from you: **which URL and version of the `adr-authoring` skill should the guide link to?** The guide names its "Checking a change" section without a link, because the repository has no deployed copy and I don't know the address.

Two things about the guide:

- **Trailers:** the agreement about the guide and the trailers is in the guide, not in ADR-0012, because it is a separate decision. A change that brings no rule and leaves none out, such as a refactoring, carries neither trailer.
- **Older records:** `0001-` to `0011-` stay as they are. They have no numbered rules, so trailers can't name them and a check reports them as unchecked.

## Request 2

### File: docs/adr/0013-refuse-algorithm-none.md

````markdown
# Refuse a token whose header names the algorithm `none`

## Status

Proposed

<!-- markdownlint-disable MD001 -->
#### Owner

@example-security-architect

#### Participants and approvers

@example-security-architect: approves this decision

#### Related ADRs

None
<!-- markdownlint-enable MD001 -->

## Context

In JSON Web Signature, the algorithm `none` marks a token that carries no signature
([RFC 7518, section 3.6](https://www.rfc-editor.org/rfc/rfc7518#section-3.6)). Anyone can write such a token with any
content, so a service that accepts it trusts claims that nobody signed.

## Decision

We will refuse a token whose header names the algorithm `none`, with HTTP 401 and a reason code of its own.

### Terms

- **token header**: the header that is part of the token itself, not the HTTP header that carries the token.

### Rules

#### Unsigned tokens

- **R1** (`token`, `http`). When a token header names the algorithm `none`, `internal/token/verify` refuses the token
  with the reason code `TOKEN_ALG_NONE`, and the HTTP server refuses the request with HTTP 401 and that reason code.

### Implementation notes

Adds no requirement. Return an error that carries the reason code from `internal/token/verify`, and map it to HTTP 401 in
`internal/http/`.

## Open points

- **O1.** Does R1 also cover other capitalizations of the name, such as `None` or `NONE`? The answers are the exact
  value `none` only, which R1 assumes, or any capitalization. @example-security-architect decides. Affects R1.
````

### Message to the user

I recorded the decision as ADR-0013, with one rule, ADR-0013 R1. The guide and `AGENTS.md` need no change for it.

The record is `Proposed`, so it binds nothing yet. Your notes name @example-security-architect as the approver, but give no approval date, and one question is open:

- **Should `None`, `NONE`, and other capitalizations be refused with `TOKEN_ALG_NONE` too (ADR-0013 O1)?** I assumed only the exact value `none`. Attackers have used other capitalizations to get past checks that compare only with `none`, so it matters how `internal/token/verify` treats an algorithm name it doesn't know.

Once that is answered and the record is approved, update ADR-0013 R1 if needed, remove the open point, set the status to `Accepted`, and add the `Date` heading.

For the code:

- **Where each part goes:** the check and the reason code belong in `internal/token/verify`, and the 401 response in `internal/http/`. This split also fits ADR-0012 R1 and ADR-0012 R2, which are about the imports of the token packages.
- **Missing test:** the record has no **Confirmation** section because no test covers the rule yet. I suggest one test in `internal/token/verify` for the reason code and one in `internal/http/` for the 401 response with that code. When they land, add them under **Confirmation**, which is allowed even after the record is accepted.
- **Trailer:** the change that brings the whole rule ends its commit message and pull request description with `Implements: ADR-0013 R1`.
