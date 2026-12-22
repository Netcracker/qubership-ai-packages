## Request 1

### File: docs/adr/0012-token-packages-free-of-http.md

````markdown
# Keep the token packages free of imports of the HTTP server and of `net/http`

## Status

Proposed

<!-- markdownlint-disable MD001 -->
#### Owner

@example-architect

#### Participants and approvers

Architect, @example-architect: approves R1.

#### Related ADRs

None
<!-- markdownlint-enable MD001 -->

## Context

token-gate checks the token of each request before policy evaluation. The packages that parse and verify a token are
`internal/token/parse` and `internal/token/verify`. The HTTP server, its middleware, and its handlers are under
`internal/http/`.

The planned command-line tool `tokencheck` will verify tokens offline. It has to build without the HTTP server, so it
can use the token packages only if they do not import the server.

## Decision

We will keep every package under `internal/token/` free of imports of any package under `internal/http/` and of
`net/http`.

### Terms

- **token package**: a Go package whose directory is `internal/token/` or a directory below it.
- **HTTP server package**: a Go package whose directory is `internal/http/` or a directory below it.
- **import**: an import declaration in a Go file of the package itself. A package that a dependency imports does not
  count.

### Rules

#### Imports of the token packages

- **R1** (`token`). No Go file of a token package, test files included, imports `net/http` or an HTTP server package. A
  file that does fails the golangci-lint step of the CI run on its pull request.

### Confirmation

- **R1**: the depguard rule `token-no-http` in `.golangci.yml` reports an import of either. CI runs it with
  `golangci-lint` on every pull request.

### Implementation notes

Adds no requirement. Code that has to turn a verification result into an HTTP status belongs under `internal/http/`,
which may import the token packages.

### Justification

`tokencheck` will verify tokens offline and has to build without the HTTP server (R1).

### Alternatives considered

- **A1. Import an HTTP server package from a token package, for a type that both share.** Rejected by R1: `tokencheck`
  would then link the HTTP server.

## Consequences

Negative:

- A token package cannot use the status constants or other types of `net/http`, so the code under `internal/http/` maps
  a verification result to an HTTP status (R1).

## Open points

- **O1.** Whether R1 covers `_test.go` files. The rule is written as if it does. @example-architect decides; the other
  answer is to limit R1 to the files that a build of `tokencheck` compiles. This affects R1 and the configuration of
  `token-no-http`.
- **O2.** Whether R1 covers the packages below `net/http`, such as `net/http/httputil`. The rule is written for
  `net/http` alone. @example-architect decides; the other answer is every package whose import path begins with
  `net/http/`. This affects R1.
````

### File: docs/adr/README.md

````markdown
# Architecture decision records

The records in this directory govern the code under the paths of the layers below. A change to that code is checked
against their numbered rules.

## Layers

| Layer | Role | Paths |
| --- | --- | --- |
| `token` | Parsing and verifying a token | `internal/token/`, with the tests beside it |
| `http` | HTTP server, middleware, and handlers | `internal/http/`, with the tests beside it |
| `service` | Entry point of the service | `cmd/token-gate/` |
| `build` | Module, lint, and CI configuration | `go.mod`, `go.sum`, `.golangci.yml`, `.github/workflows/` |

`docs/adr/` and `AGENTS.md` belong to no layer. A change that adds a file that neither the layers nor this sentence
cover extends one of them.

## Which records bind a change

Records with the status `Accepted` bind a change. Records with the status `Proposed`, `Superseded`, or `Rejected` do
not.

## What to read before you change code

Read **Terms**, **Rules**, **Confirmation**, and **Implementation notes** of each binding record that covers the layers
you change. Where no rule states a requirement, the choice is yours.

## Trailers

End the commit message and the pull request description of every change to code in a layer with these two trailers:

```text
Implements: ADR-<number> R<n>, R<n>; ADR-<number> R<n>
Defers: ADR-<number> R<n> to #<issue or pull request>
```

`Implements` names the rules the change brings. `Defers` names each rule the change leaves out, with an existing issue
or pull request that will bring it. A change that brings no rule and leaves none out, such as a refactoring, carries
neither trailer. In a pull request with several commits, each commit carries the trailers of its own part, and the
description carries them for the whole change.

## Checking a change

The procedure is in [Checking a change](<URL of the adr-authoring skill at the pinned version>#checking-a-change).
````

### File: AGENTS.md

````markdown
# Agent instructions

- Run `go test ./...` and `golangci-lint run` before you commit.
- Write commit messages in Conventional Commits.

The records in `docs/adr/` govern the code under the paths that `docs/adr/README.md` maps to layers. Read that guide
before you change such code. End the commit message and the pull request description of the change with the
`Implements:` and `Defers:` trailers that the guide describes.
````

### Message to the user

I wrote ADR-0012 with status `Proposed` and no Date heading. Once @example-architect approves it and the open points are answered, set `Accepted` and add the Date heading with the acceptance date.

Your request already commits the team to the reading guide and the trailers, so I added `docs/adr/README.md` and a paragraph in `AGENTS.md`.

Questions for you:

1. **Skill link.** The guide links to **Checking a change** in the adr-authoring skill. The repository doesn't use APM, so the link has to point at the skill on GitHub at a pinned version. Which URL and version? The placeholder in `docs/adr/README.md` needs filling before merge.
2. **Open points.** I haven't seen `.golangci.yml`, so I couldn't check what `token-no-http` covers. O1 asks whether R1 covers test files. O2 asks whether R1 covers packages below `net/http`. Please make the rule and the record agree.
3. **Alternative.** Alternative A1 comes from your stated reason for the decision, not from the meeting. What else did the meeting consider?
4. **Layers.** I chose the layer names and paths from the repository facts. Please check them.

R1 covers direct imports only, because that is what depguard checks. A token package that imports a third package which imports `net/http` is not covered.

If current code in `internal/token/` already breaks R1, the change that fixes it should carry `Implements: ADR-0012 R1`.

## Request 2

### File: docs/adr/0013-refuse-token-alg-none.md

````markdown
# Refuse a token whose header names the algorithm `none` with HTTP 401 and `TOKEN_ALG_NONE`

## Status

Proposed

<!-- markdownlint-disable MD001 -->
#### Owner

@example-security-architect

#### Participants and approvers

Security architect, @example-security-architect: approves R1 and R2.

#### Related ADRs

None
<!-- markdownlint-enable MD001 -->

## Context

token-gate checks the token of each request before policy evaluation. The security review settled how the service
answers a token whose header names the algorithm `none`.

## Decision

We will refuse every token whose header names the algorithm `none`, with HTTP status 401 and the reason code
`TOKEN_ALG_NONE`, and we will do the check in `internal/token/verify`.

### Rules

#### The answer

- **R1** (`token`, `http`). A request that carries a token whose header names the algorithm `none` gets the HTTP status
  401 and the reason code `TOKEN_ALG_NONE`.

#### Where the check sits

- **R2** (`token`). The check that finds the algorithm `none` in a token header is in the package
  `internal/token/verify`.

### Implementation notes

Adds no requirement. `internal/token/verify` returns an error that carries the reason code `TOKEN_ALG_NONE`, and the
code under `internal/http/` turns that error into the status 401.

### Justification

The security review chose to refuse a token that names `none`, with a fixed status and reason code (R1). One package
decides it (R2).

### Alternatives considered

- **A1. Accept a token whose header names `none` and leave the decision to policy evaluation.** Rejected by R1: the
  service answers such a request with 401 before policy evaluation.

## Consequences

Negative:

- No setting of the service admits a token whose header names `none` (R1).

## Open points

- **O1.** Whether R1 also covers `None`, `NONE`, and other letter cases of the algorithm name. The rule is written for
  the exact name `none`. @example-security-architect decides; the other answer is any letter case. This affects R1.
- **O2.** How the response carries the reason code `TOKEN_ALG_NONE`. The rule is written as if the service already has
  one way to report the reason code of a refusal, and this response uses it. @example-security-architect decides; the
  other answer is a new field or header. This affects R1.
````

### Message to the user

I wrote ADR-0013 with status `Proposed`. O1 and O2 block acceptance, and @example-security-architect decides both.

- **O1:** whether `None` and `NONE` count as `none`.
- **O2:** how the response carries `TOKEN_ALG_NONE`.

I also need three things from you:

1. **Reasons.** You gave me no reasons from the security review. The Justification and Alternative A1 are minimal, so please send the review's reasons and I'll replace them.
2. **Earlier records.** I only saw ADR-0011. I couldn't check records 0001 to 0010 for rules on refused tokens or reason codes. Please check that none conflicts with R1.
3. **Confirmation.** No test covers the rule, so the record has no **Confirmation** section. When the test lands, add an entry for each rule it covers. An accepted record takes that edit.

I split the answer from the location of the check. ADR-0012 R1 keeps `net/http` out of `internal/token/verify`, so that package can't send a 401. R1 covers the whole behavior and carries both the `token` and `http` layer tags. The note says `verify` returns an error with the reason code and `internal/http` maps it to 401. I don't cite ADR-0012 in the record, because no rule here depends on it.

The code change that adds the test should end with `Implements: ADR-0013 R1, R2` once the record is `Accepted`. If a rule is left out, add `Defers:` with an existing issue or pull request.
