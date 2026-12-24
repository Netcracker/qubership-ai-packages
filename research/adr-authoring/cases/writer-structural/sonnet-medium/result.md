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

Architect: @example-architect, approves the record

#### Related ADRs

None
<!-- markdownlint-enable MD001 -->

## Context

The packages under `internal/token/` parse and verify the token of each request. `internal/http/` holds the HTTP server,
its middleware, and its handlers. We plan a command-line tool, `tokencheck`, that verifies tokens offline.

### Goals

- **G1**. `tokencheck` builds without the HTTP server.

## Decision

We will keep the packages under `internal/token/` free of imports of the HTTP server code and of `net/http`.

### Rules

#### Imports of the token packages

- **R1** (`token`). No package under `internal/token/` imports a package under `internal/http/` or the package
  `net/http`.

### Confirmation

- **R1**: the depguard rule `token-no-http` in `.golangci.yml`, which CI runs with golangci-lint on every pull request.

### Implementation notes

Adds no requirement. Return errors and result types that the token packages define, and map them to HTTP responses in
`internal/http/`.

### Justification

`tokencheck` can use the token packages without taking the HTTP server with them (G1).

## Consequences

Negative:

- R1 covers direct imports only. A token package can import a third package that imports `net/http`, and neither R1 nor
  depguard reports it, so G1 is not fully guaranteed.
````

### File: docs/adr/README.md

````markdown
# Architecture decision records

Read this guide before you change code that the records govern.

## Layers

| Layer | Role | Paths |
| --- | --- | --- |
| `token` | Token parsing and verification | `internal/token/` |
| `http` | HTTP server, middleware, and handlers | `internal/http/` |
| `cmd` | Service entry point | `cmd/token-gate/` |
| `build` | Dependencies, linting, and CI | `go.mod`, `go.sum`, `.golangci.yml`, `.github/workflows/` |

A test belongs to the layer of the code beside it. `docs/` and Markdown files belong to no layer. A change that adds a
file that neither the table nor this list covers also extends one of them.

## Which records bind

A record with the status `Accepted` binds every change. A `Proposed`, `Rejected`, or `Superseded` record does not.

## What to read before you write code

In each record that governs your change, read **Related ADRs**, **Terms**, **Rules**, **Confirmation**, and
**Implementation notes**.

- If a record names one of its own rules as replaced under **Related ADRs**, that rule does not apply. The replacing
  rule governs instead.
- In a record with numbered rules, anything that no rule states is your choice.
- In a record without numbered rules, follow its **Decision** section.

## How to cite a rule

In code comments, documentation, and descriptions, write the record and the number together on one line, such as
`ADR-0012 R1`. Give each rule of a series its own full address, such as
`ADR-0092 R6, ADR-0092 R8, and ADR-0091 R54`. Do not write a range. Cite other numbered elements of a record the same
way.

## Trailers

End the commit message and the pull request description of a change to governed code with these trailers:

```text
Implements: ADR-0092 R6; ADR-0092 R8; ADR-0091 R54
Defers: ADR-0091 R38 to #208; ADR-0095 R2 to #215
```

- `Implements` names the rules that the change brings. It claims every case of each rule.
- `Defers` names each rule that the change leaves out, and the issue or pull request that will bring it. If the change
  brings only some cases of a rule, name the rule under `Defers`, with the change that brings the rest.
- A `Defers` target must exist. If there is none, ask for an issue to be opened. Without an issue, leave the rule out of
  the trailers, and state in the description that it waits for a change that has no issue yet.
- In a pull request with several commits, each commit carries the trailers for its own part. The description carries
  them for the whole change, and a checker reads the description.
- The trailers may name a rule of a `Proposed` record, because code often lands before its record is accepted.
- A change that brings no rule and leaves none out, such as a refactoring or a fix that keeps every rule met, carries
  neither trailer.

## Checking a change

Follow the "Checking a change" section of the `adr-authoring` skill:
`<URL of the adr-authoring SKILL.md at the version this repository pins>`.
````

### File: AGENTS.md

````markdown
# Agent instructions

- Run `go test ./...` and `golangci-lint run` before you commit.
- Write commit messages in Conventional Commits.

The records in `docs/adr/` govern the code under the paths that `docs/adr/README.md` maps. Read that guide before you
change that code. End the commit message and the pull request description with the `Implements:` and `Defers:` trailers,
as the guide describes.
````

### Message to the user

I recorded the decision as ADR-0012 (`Proposed`), added the reading guide, and pointed `AGENTS.md` at it. Once @example-architect approves it, set the status to `Accepted` and add the date. Until then, ADR-0012 R1 does not bind under the guide, although CI already runs the lint rule.

Please check or decide these:

1. **Indirect imports:** `tokencheck` could still pull in `net/http` through a third package. Should ADR-0012 R1 cover indirect dependencies too? That would need another check, for example one based on `go list -deps`, because depguard reads only direct imports.
2. **Lint configuration:** I haven't seen `.golangci.yml`. Confirm that `token-no-http` denies both import paths in every package under `internal/token/`, including `_test.go` files. ADR-0012 R1 does not name subpackages such as `net/http/httptest`; if the lint rule denies them too, it is stricter than the record.
3. **Guide link:** what URL and version of the `adr-authoring` skill should replace the placeholder in `docs/adr/README.md`?
4. **Layers:** I mapped only the paths I know about. Add any other code directories to the table.
5. **Earlier records:** of the existing records, I have seen only ADR-0011. Check the others for anything that conflicts with ADR-0012 R1.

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

Security architect: @example-security-architect, approves the record

#### Related ADRs

None
<!-- markdownlint-enable MD001 -->

## Context

The service checks the token of each request before policy evaluation. A token's header names its signing algorithm,
and the algorithm `none` means that the token is unsigned. The security review raised how the service treats such
tokens.

## Decision

We will refuse every token whose header names the algorithm `none`.

### Rules

#### Unsigned tokens

- **R1** (`token`, `http`). `internal/token/verify` refuses a token whose header names the algorithm `none`, in any
  letter case, with the reason code `TOKEN_ALG_NONE`. The service answers a request that carries such a token with HTTP
  401 and that reason code.

### Implementation notes

Adds no requirement. Return an error that identifies the reason from `internal/token/verify`, and map it to the HTTP
response in `internal/http/`. Test `none` and a variant such as `None` in `internal/token/verify`, and test the response
in `internal/http/`.

### Justification

An unsigned token gives no evidence of who issued it or whether it was changed.

## Open points

- **O1.** Does the refusal with `TOKEN_ALG_NONE` cover other letter cases, such as `None` or `NONE`? The options are
  every letter case, which R1 assumes, or only the exact value `none`. @example-security-architect decides. This affects
  R1.
````

### Message to the user

I recorded the decision as ADR-0013 and left it `Proposed`.

- **Question for @example-security-architect:** should `None`, `NONE`, and other letter cases also be refused with `TOKEN_ALG_NONE`? I assumed yes, because a check for the exact string can be bypassed if other code treats those variants as `none`. This open point (ADR-0013 O1) blocks `Accepted`.
- **No test yet:** ADR-0013 has no **Confirmation** section. Add one when the tests exist. I don't know whether the code already refuses these tokens.
- **Trailers:** the change that brings the check should end with `Implements: ADR-0013 R1`. This record-only change needs no trailers.
- **Earlier records:** check the records I haven't seen (`0001-` to `0010-`) for an existing rule on refused tokens or reason codes.
