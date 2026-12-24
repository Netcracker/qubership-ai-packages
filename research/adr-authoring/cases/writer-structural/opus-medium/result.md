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

- Architect, @example-architect: approves the decision

#### Related ADRs

None
<!-- markdownlint-enable MD001 -->

## Context

The service parses and verifies tokens in packages under `internal/token/`, and its HTTP server is under
`internal/http/`. We plan a command-line tool, `tokencheck`, that verifies tokens offline and has to build without the
HTTP server.

## Decision

We will keep every token package free of imports of the service's HTTP packages and of `net/http`.

### Terms

- **token package**: a Go package whose directory is under `internal/token/`.
- **imports**: a package imports another package when an import declaration in one of its own Go files, `_test.go` files
  included, names that package. An import that only a dependency of the package declares does not count.

### Rules

#### Imports of the token packages

- **R1** (`token`). No token package imports a package whose directory is under `internal/http/`.
- **R2** (`token`). No token package imports `net/http`.

### Confirmation

- **R1**: the depguard rule `token-no-http` in `.golangci.yml`, which golangci-lint runs on every pull request through
  `.github/workflows/ci.yml`.
- **R2**: the same depguard rule, `token-no-http`.

### Implementation notes

Adds no requirement. Return errors and result types that carry no HTTP types from the token packages, and map them to
HTTP responses in `internal/http/`.

## Open points

- **O1.** Do R1 and R2 also forbid an import that a token package reaches through a dependency? The rules assume that
  only direct imports count. The other answer is that every package in the dependency graph of a token package counts.
  Under the direct reading, a token package may use a library that imports `net/http`, and `tokencheck` would then
  build with `net/http`. @example-architect decides. Affects R1 and R2.
- **O2.** Do R1 and R2 cover `_test.go` files? The rules assume that they do. The other answer is that only non-test
  files count, because `tokencheck` does not compile the tests. @example-architect decides. Affects R1 and R2.
````

### File: docs/adr/README.md

````markdown
# Architecture decision records

The records in this directory govern the code under the paths that this guide maps. Read the records that govern your
code before you change it.

## Layers

A rule names the layers it constrains in parentheses after its number, such as `(token)`.

| Layer | Role | Paths |
| --- | --- | --- |
| `token` | Token parsing and verification | `internal/token/` |
| `http` | HTTP server, middleware, and handlers | `internal/http/` |
| `cmd` | Entry point of the service | `cmd/token-gate/` |
| `build` | Dependencies, linter settings, and CI | `go.mod`, `go.sum`, `.golangci.yml`, `.github/workflows/` |

A test beside its code belongs to the layer of that code.

These paths belong to no layer: `docs/adr/` and `AGENTS.md`.

A change that adds a file covered by neither the table nor that list extends one of them.

## Which records bind a change

`Accepted` records bind a change. `Proposed`, `Superseded`, and `Rejected` records do not.

## What to read in a record

Read **Terms**, **Rules**, **Confirmation**, and **Implementation notes**. Anything that no rule states is your choice.

Records `0001-` to `0011-` have no numbered rules. Read their **Decision** section instead. The trailers cannot name
them.

## How to cite a rule

Write the record and the rule number, separated by one space: `ADR-0012 R1`. Use this form in code comments,
documentation, commit messages, and pull request descriptions. Premises (`P1`), goals (`G1`), alternatives (`A1`), and
open points (`O1`) take the same form.

- Give each rule its own address, and do not write a range: `ADR-0012 R1 and ADR-0012 R2`.
- Keep the whole address on one line.

Inside the record that defines a rule, the number alone is enough, except under **Related ADRs**.

## Trailers

End the commit message and the pull request description of every change to code under the mapped paths with these
trailers:

```text
Implements: ADR-NNNN Rn; ADR-NNNN Rn
Defers: ADR-NNNN Rn to #NNN
```

- `Implements` names each rule that the change brings in full.
- `Defers` names each rule that the change leaves out, or brings only in part, and the existing issue or pull request
  that will bring the rest. If there is no such issue, open one first. Until it exists, leave the rule out of the
  trailers and name it in the description as waiting for an issue.
- Leave out a trailer that has nothing to name. A change that brings no rule and leaves none out, such as a refactoring,
  carries neither trailer.
- In a pull request with several commits, each commit carries the trailers of its own part, and the description carries
  the trailers of the whole change.
- The trailers may also name a rule of a `Proposed` record.

## Checking a change

To check a change against the rules, follow the section **Checking a change** of the `adr-authoring` skill:
`<link to the skill's SKILL.md on GitHub, at a pinned version>`.
````

### File: AGENTS.md

````markdown
# Agent instructions

- Run `go test ./...` and `golangci-lint run` before you commit.
- Write commit messages in Conventional Commits.

The records in `docs/adr/` govern the code under the paths that [the reading guide](docs/adr/README.md) maps. Read the
guide before you change that code. End the commit message and the pull request description with the `Implements:` and
`Defers:` trailers, as the guide describes.
````

### Message to the user

I recorded the import decision as ADR-0012. I also added the reading guide the team agreed on, in `docs/adr/README.md`, and a paragraph in `AGENTS.md` that points agents to it.

ADR-0012 is `Proposed`, so it does not bind changes yet. To accept it, @example-architect needs to approve it and settle two questions:

1. **ADR-0012 O1: do indirect imports count?** I assumed that only direct imports do, which matches what depguard can check. A token package could then still use a library that imports `net/http`, and `tokencheck` would build with `net/http`. If indirect imports should count, `token-no-http` is not enough, and CI needs a check of the full dependency graph, for example one based on `go list -deps`.
2. **ADR-0012 O2: do the rules cover `_test.go` files?** I assumed that they do. I haven't seen `.golangci.yml`, so please check that `token-no-http` covers the same files as the answer you choose.

Once both are settled, update the terms if needed, remove the open points, set the status to `Accepted`, and add the `Date` heading.

**Before you merge:** which link should the guide use for the `adr-authoring` skill? I don't have its GitHub address or the version you want to pin, so the last section of the guide has a visible placeholder.

Please also check the guide's layer map. It covers only the paths you described, so any other files in the repository need to be added to a layer or to the list of paths outside the layers. `tokencheck` will need an entry when its code arrives.

The eleven existing records are unchanged. They have no numbered rules, so the trailers can't name them, and a check of a change will list them as unchecked.

## Request 2

### File: docs/adr/0013-refuse-tokens-with-algorithm-none.md

````markdown
# Refuse a token whose header names the algorithm `none`

## Status

Proposed

<!-- markdownlint-disable MD001 -->
#### Owner

@example-security-architect

#### Participants and approvers

- Security architect, @example-security-architect: approves the decision

#### Related ADRs

None
<!-- markdownlint-enable MD001 -->

## Context

The algorithm `none` marks a token that has no signature
([RFC 7518, section 3.6](https://www.rfc-editor.org/rfc/rfc7518#section-3.6)). Anyone can write such a token, with any
claims, and nothing in it shows who issued it.

## Decision

We will refuse every token whose header names the algorithm `none`, and give the refusal a reason code of its own.

### Terms

- **algorithm `none`**: the exact lowercase value `none` as the algorithm in the token's own header. The HTTP headers of
  the request are not part of the token's header.

### Rules

#### Unsigned tokens

- **R1** (`token`, `http`). When the header of a request's token names the algorithm `none`, `internal/token/verify`
  refuses the token, and the service responds to the request with HTTP 401 and the reason code `TOKEN_ALG_NONE`.

### Implementation notes

Adds no requirement. Return an error that identifies the reason code from `internal/token/verify`, and map that error to
the HTTP response in `internal/http/`.

## Open points

- **O1.** Do other capitalizations, such as `None` and `NONE`, count as the algorithm `none`? R1 assumes that only the
  exact value `none` does. The other answer is to compare without regard to case.
  @example-security-architect decides. Affects R1.
- **O2.** Where does the response carry the reason code: in the body or in a response header? R1 assumes that the
  response carries it and does not fix the place. @example-security-architect decides. Affects R1.
````

### Message to the user

I recorded the decision as ADR-0013. It is `Proposed`, so it does not bind changes yet. To accept it, @example-security-architect needs to approve it and settle two questions:

1. **ADR-0013 O1: do `None` and `NONE` count as `none`?** I assumed that only the exact lowercase value does. Varying the case is a known way around checks for `none`. If the service doesn't already refuse unknown algorithms, I recommend comparing without regard to case.
2. **ADR-0013 O2: where does the 401 response carry `TOKEN_ALG_NONE`, in the body or in a header?** If the service already has a fixed place for reason codes, that settles it.

Once both are settled, update the term and ADR-0013 R1 to match, remove the open points, set the status to `Accepted`, and add the `Date` heading.

**Missing test:** the record has no **Confirmation** section because no test covers ADR-0013 R1 yet. One request-level test would cover it: send a token whose header names `none`, then expect HTTP 401 and `TOKEN_ALG_NONE`. When it lands, add its name under **Confirmation**, which is allowed even after the record is accepted.

ADR-0013 R1 is tagged with both the `token` and `http` layers: the check sits in `internal/token/verify`, and the 401 response comes from `internal/http/`. The reading guide already maps both, so it needs no change.

This change adds only the record, so it carries no trailers. The change that brings the code should end with `Implements: ADR-0013 R1`.
