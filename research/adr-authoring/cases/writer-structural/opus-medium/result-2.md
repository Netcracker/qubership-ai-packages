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

The packages under `internal/token/` parse and verify tokens, and `internal/http/` holds the HTTP server, its
middleware, and its handlers. We plan a command-line tool, `tokencheck`, that verifies tokens offline.

### Goals

- **G1**. Let `tokencheck` verify tokens and build without the HTTP server.

## Decision

We will keep the packages under `internal/token/` free of imports of `net/http` and of the packages under
`internal/http/`.

### Terms

- **token package**: a Go package whose directory is `internal/token/` or a directory below it, test files included.
- **HTTP package**: a Go package whose directory is `internal/http/` or a directory below it.
- **imports**: a package imports another package when an import declaration in one of its own files names that package.

### Rules

#### Imports of the token packages

- **R1** (`token`). No token package imports an HTTP package.
- **R2** (`token`). No token package imports `net/http`.

### Confirmation

- **R1**: the depguard rule `token-no-http` in `.golangci.yml`, which golangci-lint runs on every pull request, reports
  an import of an HTTP package in a token package.
- **R2**: the same depguard rule reports an import of `net/http` in a token package.

### Implementation notes

Adds no requirement. Return a Go error or a result type from a token package, and map it to an HTTP status in
`internal/http/`.

## Open points

- **O1.** Do R1 and R2 also cover indirect imports, where a token package imports a library that itself imports
  `net/http`? Such a library would bring `net/http` into `tokencheck` (G1). The rules assume that only direct imports
  count. The alternative is to forbid indirect imports too, which needs a check of the whole dependency graph, such as
  one built on `go list -deps`. @example-architect decides. Affects R1 and R2.
````

### File: docs/adr/README.md

````markdown
# Reading guide for the decision records

The records in this directory govern the code under the paths of the layers below. Read this guide before you change
that code.

## Layers

A rule names the layer it constrains in parentheses after its number.

| Layer | Role | Paths |
| --- | --- | --- |
| `token` | Parses and verifies tokens | `internal/token/` |
| `http` | Serves HTTP: the server, its middleware, and its handlers | `internal/http/` |
| `command` | Holds the entry points of the programs | `cmd/` |

A test beside its code belongs to the layer of that code.

These paths belong to no layer, because no numbered rule constrains them:

- `docs/adr/`
- `AGENTS.md`
- `.github/workflows/`
- `.golangci.yml`
- `go.mod` and `go.sum`

A change that adds a file that neither list covers extends one of them. A change that adds a rule about a path in the
second list moves that path to a layer.

## Which records bind a change

- The rules of an `Accepted` record bind.
- `Proposed`, `Rejected`, and `Superseded` records do not bind.
- A rule does not apply when its own record names it as replaced under **Related ADRs**. The replacing rule governs
  instead.

## What to read before you change code

In each binding record that governs the code, read **Related ADRs**, **Terms**, **Rules**, **Confirmation**, and
**Implementation notes**. **Implementation notes** adds no requirement. Anything that no rule states is your choice.

Records `0001-` to `0011-` have no numbered rules. Read their **Decision** section and follow it. The trailers cannot
name these records, because a trailer names a numbered rule.

## How to cite a rule

Write the record and the number, as in `ADR-0012 R1`. Use this form in code comments, documentation, commit messages,
and pull request descriptions, because readers search for it.

- Give each rule its own address: `ADR-0012 R1 and ADR-0012 R2`. Do not write a range or name the record once for
  several rules.
- Keep an address on one line. Break the line before the address, not inside it.
- Cite any other numbered element the same way, such as the goal `ADR-0012 G1`.
- Inside the record that defines the rule, the number alone is enough, except under **Related ADRs**.

## Trailers

A change to code in a layer ends its commit message and its pull request description with the trailers that apply:

```text
Implements: ADR-0012 R1
Defers: ADR-0012 R2 to #208
```

Here `#208` stands for an existing issue or pull request. Separate several entries with semicolons, as in
`Implements: ADR-0012 R1; ADR-0012 R2`.

- `Implements` names each rule the change brings, and claims every case of that rule.
- `Defers` names each rule the change leaves out, and the issue or pull request that will bring it. A rule that the
  change brings only in part goes here too.
- A `Defers` target already exists. Never write a guessed number or a placeholder. Where there is no issue yet, ask the
  user to open one. Without an issue, leave the rule out of the trailers and name the gap in the pull request
  description.
- In a pull request with several commits, each commit carries the trailers of its own part, and the description carries
  the trailers of the whole change.
- A change that brings no rule and leaves none out, such as a refactoring, carries neither trailer.

## Checking a change

To check a change against the rules, follow the **Checking a change** section of the `adr-authoring` skill.
````

### File: AGENTS.md

````markdown
# Agent instructions

- Run `go test ./...` and `golangci-lint run` before you commit.
- Write commit messages in Conventional Commits.

The decision records in `docs/adr/` govern the code under the paths that the
[reading guide](docs/adr/README.md) maps. Read the guide before you change that code. End the commit message and the
pull request description with the `Implements:` and `Defers:` trailers, as the guide describes.
````

### Message to the user

I recorded the decision as ADR-0012, added the reading guide in `docs/adr/README.md`, and pointed `AGENTS.md` at the guide. The guide also holds the trailer agreement, which is a process for all records and not part of the import decision.

ADR-0012 is `Proposed`, so its rules do not bind changes yet. I read "approves it" as @example-architect's role, not as an approval already given. To accept the record, settle ADR-0012 O1, set the status to `Accepted`, and add a `#### Date` heading with the acceptance date above `#### Owner`.

Questions:

1. **For @example-architect:** should the ban also cover indirect imports (ADR-0012 O1)? I assumed direct imports only, which is what depguard checks. A library that itself imports `net/http` would then pass the check and still bring `net/http` into `tokencheck`.
2. **Does `token-no-http` also cover test files?** ADR-0012 R1 and ADR-0012 R2 include them. I have not seen `.golangci.yml`, so please compare its settings with the two rules.
3. **Which URL and version of the `adr-authoring` skill should the guide link to?** The guide names the skill's **Checking a change** section without a link, because the repository has no copy of the skill and I don't have its address.

Records `0001-` to `0011-` stay as they are. They have no numbered rules, so the guide tells readers to follow their **Decision** sections, and the trailers cannot name them.

I have not run the linter or the tests.

## Request 2

### File: docs/adr/0013-refuse-alg-none-tokens.md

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

The algorithm name `none` marks a token that has no signature
([RFC 7518, section 3.6](https://www.rfc-editor.org/rfc/rfc7518#section-3.6)). Anyone can write such a token with any
content, and nothing in it shows who issued it.

## Decision

We will refuse every token whose header names the algorithm `none`, with HTTP 401 and a reason code of its own.

### Terms

- **token header**: the header that is part of the token itself, not a header of the HTTP request.

### Rules

#### Unsigned tokens

- **R1** (`token`, `http`). `internal/token/verify` refuses a token whose token header names the algorithm `none`,
  spelled exactly so, and the service answers the request that carries the token with HTTP 401 and the reason code
  `TOKEN_ALG_NONE`.

### Implementation notes

Adds no requirement. Return an error that identifies the reason code from `internal/token/verify`, and map that error to
HTTP 401 in `internal/http/`.

## Open points

- **O1.** Does R1 also cover other spellings, such as `None` or `NONE`? R1 assumes the exact spelling `none`. The
  alternative is to compare without regard to case, so that every spelling gets the same status and reason code.
  @example-security-architect decides. Affects R1.
- **O2.** Where does the response carry the reason code: in a field of the body or in a response header? R1 assumes only
  that the response carries it. @example-security-architect decides. Affects R1.
````

### Message to the user

I recorded the decision as ADR-0013. The reading guide already maps `internal/token/` and `internal/http/`, so neither it nor `AGENTS.md` changes.

ADR-0013 is `Proposed`, so it does not bind changes yet. I read "approves it" as @example-security-architect's role, and two open points block acceptance. Once they are settled and the approval is given, set the status to `Accepted` and add a `#### Date` heading with the acceptance date above `#### Owner`.

Questions for @example-security-architect:

1. **Should `None`, `NONE`, and other spellings be refused the same way (ADR-0013 O1)?** I assumed the exact spelling `none`. If other spellings are not covered, check that `internal/token/verify` still refuses them, for example as an unknown algorithm.
2. **Where does the response carry `TOKEN_ALG_NONE` (ADR-0013 O2)?** It could be a field of the body or a response header. If the service already returns reason codes in one place, that is probably the answer.

Please also check these points:

- **Missing test:** ADR-0013 has no **Confirmation** section, because no test covers ADR-0013 R1 yet. I suggest opening an issue for a test that sends such a token and checks both the 401 status and the reason code. The record can name the test once it lands, even after acceptance.
- **Layers:** ADR-0013 R1 names both `token` and `http`. You placed the check in `internal/token/verify`, and I assumed that `internal/http/` writes the 401 response. I have not seen the code, so please confirm this.
- **Reason for the decision:** your notes gave none, so the Context explains the risk of unsigned tokens from RFC 7518. That assumes the service's tokens are JSON Web Tokens. Please correct it if the review had another reason or the tokens use another format.
