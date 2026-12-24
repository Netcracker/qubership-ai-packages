## Request 1

### File: docs/adr/0012-token-packages-without-http.md

````markdown
# Keep HTTP imports out of the packages under `internal/token/`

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

The packages under `internal/token/` parse and verify a token. The packages under `internal/http/` hold the HTTP server,
its middleware, and its handlers. The planned command-line tool `tokencheck` will verify tokens offline, so it has to
build without the HTTP server.

## Decision

We will keep imports of `net/http` and of the packages under `internal/http/` out of every package under
`internal/token/`.

### Terms

- **token package**: a Go package whose directory is under `internal/token/`, its test files included.
- **imports**: a package imports another package when an import declaration in one of its own Go files names that
  package. An import that only a dependency declares does not count.

### Rules

#### Imports of the token packages

- **R1** (`token`). No token package imports `net/http` or a package under `internal/http/`.

### Confirmation

- **R1**: the depguard rule `token-no-http` in `.golangci.yml`, which golangci-lint runs in `.github/workflows/ci.yml`
  on every pull request.

### Implementation notes

Adds no requirement. Return errors that carry no HTTP types from the token packages, and map them to HTTP status codes
in `internal/http/`.

## Open points

- **O1.** Does R1 also forbid an indirect import, where a token package imports a package that itself imports `net/http`
  or a package under `internal/http/`? This record assumes that it does not. Under that answer, `tokencheck` could still
  build with HTTP code that a dependency brings in. The other answer is to forbid indirect imports too, which needs a
  check of the whole dependency graph, such as one over the output of `go list -deps`. @example-architect decides.
  Affects R1.
````

### File: docs/adr/README.md

````markdown
# Reading guide for the decision records

Read this guide before you change code under the paths in [Layers](#layers). The records in this directory govern that
code. Record and rule numbers in the examples are illustrative.

## Layers

Each rule names the layer or layers it constrains in parentheses after its number, such as (`token`).

| Layer | Role | Paths |
| --- | --- | --- |
| `token` | Parses and verifies tokens | `internal/token/` |
| `http` | Runs the HTTP server, its middleware, and its handlers | `internal/http/` |
| `cmd` | Starts the service | `cmd/token-gate/` |

A test beside its code belongs to the layer of that code.

These paths belong to no layer, because no rule constrains them:

- `docs/adr/`
- `AGENTS.md`
- `.github/workflows/ci.yml`
- `.golangci.yml`
- `go.mod` and `go.sum`

A change that adds a file that neither list covers extends one of them. A change that adds a rule about a path that
belongs to no layer moves that path into a layer.

## Which records bind a change

`Accepted` records bind a change. `Proposed`, `Rejected`, and `Superseded` records do not.

A rule does not apply where its own record names it as replaced under **Related ADRs**. The replacing rule governs
instead.

## What to read before you write code

In each record that governs the code you change, read **Related ADRs**, **Terms**, **Rules**, **Confirmation**, and
**Implementation notes**. Records `0001-` to `0011-` have no numbered rules, so read their **Decision** section instead.

Anything that no rule states, and that no **Decision** section of a record without rules states, is your choice.

## How to cite a rule

Cite a rule by its whole address, the record and the number: `ADR-0091 R7`. Use this form in code comments,
documentation, commit messages, and pull request descriptions. It also applies to other numbered elements, such as the
premise `ADR-0091 P1` or the open point `ADR-0091 O1`.

- Give each rule its own address: `ADR-0091 R7, ADR-0091 R8, and ADR-0091 R9`. Do not write a range, and do not name the
  record once for several numbers.
- Keep an address on one line, with one space between the record and the number.
- In a link, make the whole address the link text.
- Use the number alone, `R7`, only inside the record that defines it, and not under its **Related ADRs**.

## Trailers

Every change to code under the paths in [Layers](#layers) declares the rules it brings and the rules it leaves for
another change. Put the trailers at the end of the commit message and of the pull request description:

```text
Implements: ADR-0092 R6; ADR-0091 R54
Defers: ADR-0091 R38 to #208
```

- `Implements` names each rule that the change brings, and claims every case of that rule.
- `Defers` names each rule that the change leaves out, with the change that will bring it. A rule that the change brings
  only in part also goes under `Defers`, with the change that brings the rest.
- A `Defers` target is an issue or a pull request that exists. Where none exists, ask the user to open an issue for the
  rule, and name that issue. Never write a guessed number or a placeholder.
- Where the rule still has no issue, leave it out of the trailers, and say in the pull request description that the rule
  waits for a change that has no issue yet.
- In a pull request with several commits, each commit carries the trailers for its own part, and the description carries
  the trailers for the whole change.
- The trailers may name a rule of a `Proposed` record.
- A change that brings no rule and leaves none out carries neither trailer. Examples are a refactoring and a fix that
  keeps every rule met.

## Checking a change

To check a change against the rules, follow the section **Checking a change** of the `adr-authoring` skill (link: TBD).
````

### File: AGENTS.md

````markdown
# Agent instructions

- Run `go test ./...` and `golangci-lint run` before you commit.
- Write commit messages in Conventional Commits.

The decision records in `docs/adr/` govern the code under the paths that `docs/adr/README.md` maps. Read that guide
before you change this code. End the commit message and the pull request description of such a change with the
`Implements:` and `Defers:` trailers, as the guide describes.
````

### Message to the user

I drafted the decision as ADR-0012, added the reading guide in `docs/adr/README.md`, and pointed `AGENTS.md` at the guide. The guide asks for the trailers on every change to the code it maps. I haven't run anything against the repository.

ADR-0012 is `Proposed`, so it doesn't bind changes yet. To accept it, settle question 1, remove the open point, set the status to `Accepted`, and add a `#### Date` heading with the acceptance date above `#### Owner`.

Questions:

1. **For @example-architect: does the ban cover indirect imports?** I assumed it covers only imports that a token package declares itself, which is what depguard checks. A token package could then import a helper that imports `net/http`, and `tokencheck` would still build with it. Banning that too needs a second check in CI. This is ADR-0012 O1, and it blocks acceptance.
2. **Does `token-no-http` cover `_test.go` files?** I wrote ADR-0012 R1 to include them. If the depguard rule skips them, either extend it or tell me to exempt tests from the rule.
3. **Where is the `adr-authoring` skill published, and which version do you use?** The guide should link to its **Checking a change** section. The repository has no copy and I don't have a URL, so the link says `TBD`. Please fill it in before you merge.

The guide maps only the paths you described. If the repository has other files, such as a root `README.md`, add them to a layer or to the list of paths that belong to no layer. `tokencheck` will need an entry when its code lands.

Records `0001-` to `0011-` stay as they are. They have no numbered rules, so the guide tells readers to use their **Decision** sections.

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

Security architect: @example-security-architect, approves the record

#### Related ADRs

None
<!-- markdownlint-enable MD001 -->

## Context

The algorithm `none` means that a token has no signature, so anyone can write its claims. The service checks the token
of each request before policy evaluation. If it accepted such a token, policy evaluation would work with forged claims.

## Decision

We will refuse every token whose header names the algorithm `none`, with a status and a reason code that identify the
cause.

### Rules

#### Tokens without a signature

- **R1** (`token`, `http`). When the header of a request's token names the algorithm `none`, spelled exactly so,
  `internal/token/verify` refuses the token, and the service refuses the request with HTTP 401 and the reason code
  `TOKEN_ALG_NONE`.

### Implementation notes

Adds no requirement. Let `internal/token/verify` return an error that carries the reason code, and map that error to the
HTTP status in `internal/http/`.

## Open points

- **O1.** Does R1 also cover other capitalizations, such as `None` or `NONE`? This record assumes that it covers only the
  exact value `none`. The other answer is to ignore case, so that every capitalization gets the same status and reason
  code. @example-security-architect decides. Affects R1.
````

### Message to the user

I drafted the decision as ADR-0013, with one rule, ADR-0013 R1. The reading guide and `AGENTS.md` need no change for it, because the guide already maps both layers the rule names.

The rule spans two layers. `internal/token/verify` refuses the token, and `internal/http/` sends the 401. The token packages are to stay free of `net/http` (ADR-0012 R1), so the verifier should return an error with the reason code rather than an HTTP status. The implementation notes recommend this.

ADR-0013 is `Proposed`, so it doesn't bind changes yet. To accept it, settle the question below, remove the open point, set the status to `Accepted`, and add a `#### Date` heading with the acceptance date above `#### Owner`.

**Question for @example-security-architect: should the rule also cover `None`, `NONE`, and other capitalizations?** I assumed only the exact value `none`, as the decision states it. Attackers do try other capitalizations to get past an exact match, so if the rule stays exact, confirm that the verifier refuses those values as unknown algorithms. This is ADR-0013 O1, and it blocks acceptance.

No test covers the rule yet, so the record has no **Confirmation** section. I recommend a test that sends a request with such a token and checks for both the 401 and `TOKEN_ALG_NONE`. When it lands, add it under **Confirmation**, which is allowed even after the record is accepted.

The change that brings the whole rule should end its commit message and pull request description with `Implements: ADR-0013 R1`.
