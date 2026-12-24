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

The packages under `internal/token/` parse and verify tokens, and the packages under `internal/http/` hold the HTTP
server, its middleware, and its handlers. The planned command-line tool `tokencheck` will verify tokens offline.

### Goals

- **G1**. Let `tokencheck` reuse the token packages and build without the HTTP server.

## Decision

We will keep every package under `internal/token/` free of imports of the packages under `internal/http/` and of
`net/http`.

### Terms

- **token package**: a Go package whose directory is `internal/token` or is below it.
- **HTTP package**: a Go package whose directory is `internal/http` or is below it.
- **imports**: a package imports another package when an import declaration in any of its Go files, test files included,
  names that package.

### Rules

#### Imports of the token packages

- **R1** (`token`). No token package imports an HTTP package.
- **R2** (`token`). No token package imports `net/http`.

### Confirmation

- **R1**: the depguard rule `token-no-http` in `.golangci.yml`, which CI runs through golangci-lint on every pull
  request, fails when a token package imports an HTTP package.
- **R2**: the same depguard rule fails when a token package imports `net/http`.

### Implementation notes

Adds no requirement. Return Go errors from the token packages, and map them to HTTP status codes in `internal/http/`.

## Consequences

Negative:

- R1 and R2 cover only direct imports. A token package that imports a third package still brings in `net/http` if that
  package imports it, so a review of a new dependency has to consider G1.
````

### File: docs/adr/README.md

````markdown
# Architecture decision records

Read this guide before you change code under the paths in [Layers](#layers). It says which records bind a change, what
to read in them, and how to cite their rules.

## Layers

A rule names the layer it constrains in parentheses after its number.

| Layer | Role | Paths |
| --- | --- | --- |
| `token` | Parses and verifies tokens | `internal/token/` |
| `http` | HTTP server, middleware, and handlers | `internal/http/` |
| `cmd` | Entry points of the programs | `cmd/` |
| `build` | Dependencies, lint settings, and CI | `go.mod`, `go.sum`, `.golangci.yml`, `.github/workflows/` |

A test beside its code belongs to the layer of that code.

These paths belong to no layer: `docs/adr/` and `AGENTS.md`.

A change that adds a file that neither the table nor this list covers extends one of them.

## Which records bind a change

`Accepted` records bind a change. `Proposed`, `Superseded`, and `Rejected` records do not.

## What to read

In each record that governs the code you change, read **Terms**, **Rules**, **Confirmation**, and **Implementation
notes**. Anything no rule states is your choice.

Some older records have no numbered rules. Read their **Decision** section instead. They have no rule to name in the
trailers.

## Cite a rule

Cite a rule, or another numbered element such as a goal, by its record and number: `ADR-0012 R1`. Use this form in code
comments, documentation, commit messages, and pull request descriptions, so that a search for the address finds every
citation.

- Give each rule its own address: `ADR-0012 R1 and ADR-0012 R2`. Do not write a range or name the record once for
  several rules.
- Keep an address on one line. Break the line before the address, not inside it.
- Inside the record that defines the rule, the number alone is enough: `R1`.

## Trailers

End the commit message and the pull request description of every change to code under the paths in [Layers](#layers)
with the trailers that apply:

```text
Implements: ADR-<number> R<number>; ADR-<number> R<number>
Defers: ADR-<number> R<number> to #<issue or pull request>
```

- `Implements` names each rule that the change brings in full.
- `Defers` names each rule that the change leaves out, or brings only in part, and the change that will bring the rest.
  The target is an issue or a pull request that exists. If there is none, open an issue first. Until it exists, leave
  the rule out of the trailers and say in the description that the rule has no issue yet.
- A change that brings no rule and leaves none out, such as a refactoring, carries neither trailer.
- In a pull request with several commits, each commit carries the trailers of its own part, and the description carries
  the trailers of the whole change.
- The trailers may name a rule of a `Proposed` record, because code can land before its record is accepted.

## Check a change

To check a change against the records, follow **Checking a change** in the `adr-authoring` skill:
`<link to the skill at a pinned version>`.
````

### File: AGENTS.md

````markdown
# Agent instructions

- Run `go test ./...` and `golangci-lint run` before you commit.
- Write commit messages in Conventional Commits.

The decision records in `docs/adr/` govern the code under the paths that [their reading guide](docs/adr/README.md) maps.
Read the guide before you change that code. End the commit message and the pull request description with the
`Implements:` and `Defers:` trailers, as the guide describes.
````

### Message to the user

I recorded the decision as ADR-0012, added the reading guide in `docs/adr/README.md`, and pointed `AGENTS.md` at the guide. `.golangci.yml` and the CI workflow need no change.

**Before you merge**
- **Which link should the guide use for the checking procedure?** The guide should link to "Checking a change" in the `adr-authoring` skill, but the repository has no copy and I don't have its URL. Replace the placeholder `<link to the skill at a pinned version>` at the end of the guide.
- **Are there other files at the repository root?** The guide maps only the paths you described. Add any others, such as a license, to a layer or to the list of paths that belong to no layer.

**Before you accept the record**
- **Has @example-architect approved the record?** I read "approves it" as naming the approver, so the status is `Proposed`, and under the guide the record doesn't bind changes yet. Once it's approved, set `Accepted` and add a `#### Date` heading with the approval date after the status.
- **Are direct imports enough?** ADR-0012 R1 and ADR-0012 R2 cover direct imports, which is what depguard checks. A token package could still pull in `net/http` through a third package, and `tokencheck` would then build it in. The record lists this limit under Negative. If the architect wants to rule that out, the rules need to cover indirect imports too, with a check such as one on the output of `go list -deps`.
- **Do the rules apply to test files?** I assumed they do. Check that `token-no-http` also covers `_test.go` files, or tell me to exclude tests from the rules.

The agreement on the guide and the trailers is in the guide, not in ADR-0012, because it is a separate decision from the import rules. The eleven existing records stay as they are. They have no numbered rules, so the trailers can't name anything in them.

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

Security architect, @example-security-architect: approves the decision

#### Related ADRs

None
<!-- markdownlint-enable MD001 -->

## Context

The service checks the token of each request before policy evaluation. A token whose header names the algorithm `none`
carries no signature, so anyone can write one with any content.

## Decision

We will refuse every token whose header names the algorithm `none`, and give the refusal a reason code of its own.

### Terms

- **unsigned-algorithm token**: a token whose header gives exactly `none`, in lowercase, as its algorithm.

### Rules

#### Refusal

- **R1** (`token`, `http`). When a request carries an unsigned-algorithm token, `internal/token/verify` refuses the
  token, and the HTTP server responds with status 401 and the reason code `TOKEN_ALG_NONE`.

### Implementation notes

Adds no requirement. Return an error that identifies the reason from `internal/token/verify`, and map that error to the
status and the reason code in `internal/http/`.

## Open points

- **O1.** Does R1 also cover other spellings of the algorithm, such as `None` or `NONE`? The definition of
  unsigned-algorithm token assumes that it covers only the exact lowercase value. The alternative is to compare without
  regard to case, so that every spelling gets the same status and reason code. @example-security-architect decides.
  Affects R1.
````

### Message to the user

I recorded the decision as ADR-0013. The reading guide and `AGENTS.md` need no change, because the guide already maps both layers that ADR-0013 R1 constrains.

**Questions**
- **Should `None`, `NONE`, and other spellings get the same refusal?** The input names only `none`, so I assumed the exact lowercase value. This matters if any code reads the algorithm without regard to case, because another spelling could then get past the check. The question is ADR-0013 O1, for @example-security-architect to decide.
- **Has @example-security-architect approved the record?** The status is `Proposed`, and ADR-0013 O1 blocks acceptance. Once it's settled and the record is approved, remove the open point, set `Accepted`, and add a `#### Date` heading with the approval date.
- **Does an earlier record already decide how a token is refused?** I could see only ADR-0011. If one of the other ten sets a different status or reason code for this case, ADR-0013 has to say which part of that record it replaces.

**How the rule splits across the code:** the check is in `internal/token/verify`, and the HTTP server in `internal/http/` sends the 401. The token packages can't do that part themselves with `net/http`, because of ADR-0012 R2.

**Missing test:** ADR-0013 has no Confirmation section because no test covers the rule yet. I suggest an issue titled "Test that a token with algorithm `none` gets 401 and `TOKEN_ALG_NONE`". It should cover both the refusal in `internal/token/verify` and the HTTP response. When the test lands, add its name under Confirmation, which is allowed even after the record is accepted.

The change that brings the whole behavior ends its commit message and pull request description with `Implements: ADR-0013 R1`. This change adds only the record, so it carries no trailers.
