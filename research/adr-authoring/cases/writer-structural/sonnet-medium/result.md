## Request 1

### File: docs/adr/0012-token-packages-without-http.md

````markdown
# Keep the HTTP server and `net/http` out of the token packages

## Status

Proposed

<!-- markdownlint-disable MD001 -->
#### Owner

@example-architect

#### Participants and approvers

Architect: @example-architect, approves this record

#### Related ADRs

None
<!-- markdownlint-enable MD001 -->

## Context

The packages under `internal/token/` parse and verify tokens, and `internal/http/` holds the HTTP server, its
middleware, and its handlers. We plan a command-line tool, `tokencheck`, that verifies tokens offline.

### Goals

- **G1**. `tokencheck` can verify tokens and build without the HTTP server.

## Decision

We will keep the token packages free of imports of the HTTP server packages and of `net/http`.

### Terms

- **token package**: a Go package in `internal/token/` or in a directory below it.
- **server package**: a Go package in `internal/http/` or in a directory below it.

### Rules

#### Imports

- **R1** (`token`). No token package imports a server package.
- **R2** (`token`). No token package imports `net/http`.

### Confirmation

- **R1**: the depguard rule `token-no-http` in `.golangci.yml`, which golangci-lint runs in CI on every pull request.
- **R2**: the same depguard rule.

### Justification

With these imports forbidden, `tokencheck` can use the token packages without taking in the HTTP server through their
imports (G1).

## Consequences

Negative:

- Code that needs `net/http`, such as code that fetches data over HTTP, cannot live in a token package. This is the cost
  of keeping the packages usable by an offline tool (G1).

## Open points

- **O1.** Do R1 and R2 cover the imports of `_test.go` files? This draft assumes that they do. The other answer limits
  both rules to non-test files, which are the files that a build of `tokencheck` compiles. @example-architect decides.
````

### File: docs/adr/README.md

````markdown
# Architecture decision records

The records in this directory govern the code in the layers below. Read this guide before you change that code.

## Layers

| Layer | Role | Paths |
| --- | --- | --- |
| `token` | Parses and verifies tokens | `internal/token/` |
| `http` | Serves HTTP requests: server, middleware, handlers | `internal/http/` |
| `entrypoint` | Starts the service | `cmd/token-gate/` |
| `build` | Defines dependencies, lint settings, and CI | `go.mod`, `go.sum`, `.golangci.yml`, `.github/workflows/` |

These paths belong to no layer: `docs/adr/` and `AGENTS.md`.

A test belongs to the layer of the code beside it. If your change adds a file that neither the table nor the list
covers, add its path to one of them.

## Which records bind a change

Only `Accepted` records bind a change. `Proposed`, `Superseded`, and `Rejected` records do not.

## What to read

In each binding record that governs the code you change, read **Terms**, **Rules**, **Confirmation**, and
**Implementation notes**. Anything that no rule states is your choice. A rule that the record names as replaced under
**Related ADRs** no longer binds.

Records 0001 to 0011 have no numbered rules. Read their **Decision** section.

## How to cite a rule

Cite a rule in code comments, documentation, and descriptions as `ADR-0012 R1`. Give each rule its full address, as in
`ADR-0012 R1 and ADR-0012 R2`, and do not write a range. Keep an address on one line. Cite other numbered elements the
same way, such as `ADR-0012 G1`.

## Trailers

A change to code that a binding record governs ends its commit message and its pull request description with these
trailers:

```text
Implements: ADR-0012 R1
Defers: ADR-0012 R2 to #<issue or pull request number>
```

- `Implements` names the rules that the change brings. Name a rule here only if the change brings all of its cases.
- `Defers` names each rule that the change leaves out, with the existing issue or pull request that will bring it. If
  none exists, open an issue first. Without one, leave the rule out of the trailers and say in the description that it
  waits for a change with no issue.
- A change that brings no rule and leaves none out, such as a refactoring, has neither trailer.

In a pull request with several commits, each commit has the trailers for its own part, and the description has them for
the whole change. The trailers may also name a rule of a `Proposed` record.

## How a change is checked

Follow **Checking a change** in the `adr-authoring` skill: `<URL of the adr-authoring SKILL.md at a fixed version>`.
````

### File: AGENTS.md

````markdown
# Agent instructions

- Run `go test ./...` and `golangci-lint run` before you commit.
- Write commit messages in Conventional Commits.

## Architecture decision records

The records in `docs/adr/` govern the code under the paths that [the reading guide](docs/adr/README.md) maps to layers.
Read the guide before you change that code. End the commit message and the pull request description of such a change
with the `Implements:` and `Defers:` trailers that the guide describes.
````

### Message to the user

I added ADR-0012, the reading guide, and a paragraph in `AGENTS.md`. ADR-0012 is `Proposed`, so it does not bind changes yet.

**Before you merge**

- **Test files (ADR-0012 O1):** @example-architect, do ADR-0012 R1 and ADR-0012 R2 cover `_test.go` files? Also check that `token-no-http` matches the answer, because I have not seen `.golangci.yml`.
- **Acceptance:** once O1 is answered and removed and @example-architect approves, set the status to `Accepted` and add a `#### Date` heading with the acceptance date.
- **Skill link:** which URL and version of the `adr-authoring` skill does the repository follow? Replace the placeholder at the end of `docs/adr/README.md` with it.

**A gap in the check**

depguard checks only direct imports. A token package could import a third package that imports `net/http` or `internal/http/`, and lint would still pass. ADR-0012 R1 and ADR-0012 R2 also cover direct imports only, as the meeting stated them. If `tokencheck` must have no such dependency even indirectly, that is a stricter rule, checked for example with `go list -deps`. Do you want it?

## Request 2

### File: docs/adr/0013-refuse-alg-none.md

````markdown
# Refuse a token that names the algorithm `none`

## Status

Proposed

<!-- markdownlint-disable MD001 -->
#### Owner

@example-security-architect

#### Participants and approvers

Security architect: @example-security-architect, approves this record

#### Related ADRs

- [ADR-0012](0012-token-packages-without-http.md)
<!-- markdownlint-enable MD001 -->

## Context

The service checks the token of each request before policy evaluation. A token that uses the algorithm `none` carries no
signature, so anyone can write its contents. A security review considered how to treat such a token.

## Decision

We will refuse every token whose header names the algorithm `none`.

### Rules

#### Algorithm

- **R1** (`token`, `http`). `internal/token/verify` refuses a token whose header names the algorithm `none`, in any
  letter case, with the reason code `TOKEN_ALG_NONE`. The HTTP server answers a request that carries such a token with
  HTTP 401 and that reason code.

### Implementation notes

Adds no requirement. Return an error from `internal/token/verify` that carries the reason code, and map it to the status
in `internal/http/`. This keeps `net/http` out of the verifier (ADR-0012 R2). Test the refusal in
`internal/token/verify`, and test the status and the reason code through the HTTP server.

## Consequences

Negative:

- A client that sends unsigned tokens, for example in a test environment, gets HTTP 401 (R1).

## Open points

- **O1.** Does R1 cover other letter cases, such as `None` and `NONE`? This draft assumes that it does. The other answer
  limits R1 to the exact value `none`. @example-security-architect decides.
````

### Message to the user

I added ADR-0013 as `Proposed`, so it does not bind changes yet.

**Question for @example-security-architect (ADR-0013 O1):** should `None`, `NONE`, and other letter cases also get `TOKEN_ALG_NONE`? I assumed yes. If these are JWTs, `alg` values are case-sensitive, so the review's wording could mean only `none`. If you choose that, make sure that the other spellings are still refused.

Once O1 is answered and removed and @example-security-architect approves, set the status to `Accepted` and add a `#### Date` heading with the acceptance date.

**Missing test:** no test covers ADR-0013 R1, so the record has no **Confirmation** section. I also have not seen the code, so I don't know whether the check exists. The change that brings the check and its tests should:

- add `Implements: ADR-0013 R1` to its commit message and pull request description;
- add the tests under a new **Confirmation** heading in the record.

I have not seen records 0001 to 0010. Check that none of them decides a different status or reason code for this case.
