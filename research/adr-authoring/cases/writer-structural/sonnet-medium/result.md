## Request 1

### File: docs/adr/0012-token-packages-without-http-imports.md

````markdown
# Keep the token packages free of HTTP imports

## Status

Proposed

<!-- markdownlint-disable MD001 -->
#### Owner

@example-architect

#### Participants and approvers

Architect: @example-architect, approves the decision

#### Related ADRs

None
<!-- markdownlint-enable MD001 -->

## Context

The packages under `internal/token/` parse and verify tokens. The packages under `internal/http/` hold the HTTP server,
its middleware, and its handlers. We plan a command-line tool, `tokencheck`, that verifies tokens offline.

### Goals

- **G1**. Build `tokencheck` without the HTTP server.

## Decision

We will keep the packages under `internal/token/` from importing the HTTP server packages and `net/http`.

### Rules

#### Imports of the token packages

- **R1** (`token`). No `.go` file under `internal/token/`, test files included, imports `net/http`,
  `example/token-gate/internal/http`, or a package under `example/token-gate/internal/http/`.

### Confirmation

- **R1**: the depguard rule `token-no-http` in [`.golangci.yml`](../../.golangci.yml), which golangci-lint runs on every
  pull request through [`ci.yml`](../../.github/workflows/ci.yml).

## Consequences

Negative:

- R1 covers only the imports that a file declares. `tokencheck` can still pull in the HTTP server through a package
  outside `internal/token/` that imports it (G1).
````

### File: docs/adr/README.md

````markdown
# Architecture decision records

## Layers

A rule in a record names the layers it constrains.

| Layer | Role | Paths |
| --- | --- | --- |
| `token` | Token parsing and verification | `internal/token/` |
| `http` | HTTP server, middleware, and handlers | `internal/http/` |
| `cmd` | Program entry points | `cmd/` |
| `build` | Dependencies, lint settings, and CI | `go.mod`, `go.sum`, `.golangci.yml`, `.github/workflows/` |

A test belongs to the layer of the code beside it. `docs/` and Markdown files belong to no layer. If your change adds a
file that neither the table nor this list covers, add its path to one of them.

## Which records bind a change

`Accepted` records bind. `Proposed`, `Rejected`, and `Superseded` records do not.

## What to read before you change code

In each record that governs the code, read **Related ADRs**, **Terms**, **Rules**, **Confirmation**, and
**Implementation notes**.

- If a record names one of its own rules as replaced under **Related ADRs**, follow the replacing rule instead.
- Anything that no rule states is your choice.
- A record without numbered rules states its requirement under **Decision**.

## How to cite a rule

Write the record and the number together, such as `ADR-0092 R6`, in code comments, documentation, and descriptions.
Give each rule its own full address: `ADR-0092 R6, ADR-0092 R8, and ADR-0091 R54`. Do not write a range, and do not
break an address across lines. Cite other numbered elements the same way, such as `ADR-0092 G1`.

## Commit and pull request trailers

End the commit message and the pull request description with these trailers. The numbers here are examples:

```text
Implements: ADR-0092 R6; ADR-0091 R54
Defers: ADR-0091 R38 to #208
```

- `Implements` names the rules that your change brings. It claims every case of each rule.
- `Defers` names each rule that your change leaves out, with the issue or pull request that will bring it. If your
  change brings only some cases of a rule, name the rule here.
- A `Defers` target must be an existing issue or pull request. Never write a placeholder. If none exists, ask for an
  issue to be opened. Without one, leave the rule out of the trailers, and say in the pull request description that the
  rule waits for a change that has no issue yet.
- In a pull request with several commits, each commit carries the trailers for its own part, and the description carries
  them for the whole change.
- A change that brings no rule and leaves none out, such as a refactoring, carries neither trailer.

## How a change is checked

A reviewer or an agent checks a change by following the "Checking a change" section of the `adr-authoring` skill.
````

### File: AGENTS.md

````markdown
# Agent instructions

- Run `go test ./...` and `golangci-lint run` before you commit.
- Write commit messages in Conventional Commits.

## Architecture decision records

The records in `docs/adr/` govern the code under the paths that [`docs/adr/README.md`](docs/adr/README.md) maps. Read
that guide before you change that code. End the commit message and the pull request description with the `Implements:`
and `Defers:` trailers, as the guide describes.
````

### Message to the user

I added ADR-0012 with one rule, ADR-0012 R1, plus the reading guide and a paragraph in `AGENTS.md`.

**Status.** The record is `Proposed`, so it does not bind yet under the guide, although CI already runs the lint rule. It has no open points. Once @example-architect approves it, set it to `Accepted` and add a `#### Date` heading with that date.

**Trailers.** You said every change to governed code ends with the trailers. The guide makes one exception: a change that brings no rule and leaves none out carries neither.

**Please check**
- **Lint settings:** I haven't seen `.golangci.yml` or `ci.yml`. Confirm that `token-no-http` covers test files and denies both `net/http` and `internal/http/`. depguard matches by prefix unless an entry ends in `$`, so it may also deny `net/http/httptest`, which is stricter than ADR-0012 R1.
- **Indirect imports:** should the token packages also be barred from *depending* on the HTTP server through another package? depguard does not catch that. If so, ADR-0012 R1 needs to say it, with a check based on `go list -deps`. It is easiest to change before the record is accepted.
- **Skill link:** what URL or path should the guide link for "Checking a change"? The guide names the section without a link, because I don't have one.

I did not check the existing code against ADR-0012 R1.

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

Security architect: @example-security-architect, approves the decision

#### Related ADRs

- [ADR-0012: Keep the token packages free of HTTP imports](0012-token-packages-without-http-imports.md)
<!-- markdownlint-enable MD001 -->

## Context

A security review examined tokens whose header names the algorithm `none`. Such a token declares that it has no
signature to verify.

## Decision

We will refuse every token whose header names the algorithm `none`.

### Rules

#### Token verification

- **R1** (`token`, `http`). `internal/token/verify` refuses a token whose header names the algorithm `none`, in any
  letter case, and the service answers the request that carries that token with HTTP 401 and the reason code
  `TOKEN_ALG_NONE`.

### Implementation notes

Adds no requirement. Return an error from `internal/token/verify` that identifies this refusal, and map it to the status
and reason code in `internal/http/`. This keeps within the imports that
[ADR-0012 R1](0012-token-packages-without-http-imports.md) allows.

## Open points

- **O1.** Does the refusal cover other spellings, such as `None` and `NONE`? R1 assumes that it does. The other answer
  is that R1 covers only the exact value `none`. @example-security-architect decides. Affects R1.
````

### Message to the user

I added ADR-0013 with one rule, ADR-0013 R1. It is `Proposed`.

**Question for @example-security-architect (ADR-0013 O1):** should `None`, `NONE`, and other spellings also get `TOKEN_ALG_NONE`? I assumed yes, because a check that matches only the exact lowercase value is easy to get around if later code ignores case. This has to be settled before the record can be accepted.

**No test yet.** The record therefore has no **Confirmation** section. I suggest opening an issue such as "Test the refusal of `alg: none` tokens", covering:
- the refusal in `internal/token/verify`
- the 401 status and `TOKEN_ALG_NONE` code at the HTTP level
- the spellings that ADR-0013 O1 settles

Once the tests exist, add them under **Confirmation**.

**Trailers.** This documentation change needs none. A later change that brings every case of ADR-0013 R1 ends with `Implements: ADR-0013 R1`.

**Not checked**
- I haven't seen the code, so I don't know whether it already returns this status and reason code.
- I haven't read ADR-0001 through ADR-0011. Check that none of them already decides how this case is refused.
