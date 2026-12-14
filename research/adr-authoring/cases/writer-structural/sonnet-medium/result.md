## Request 1

### File: docs/adr/0012-token-packages-free-of-http.md

````markdown
# Keep the `internal/token` packages free of imports of `internal/http` and `net/http`

## Status

Proposed

<!-- markdownlint-disable MD001 -->
#### Owner

@example-architect

#### Participants and approvers

Architect, @example-architect: approves R1 and R2.

#### Related ADRs

None
<!-- markdownlint-enable MD001 -->

## Context

`internal/token/parse` and `internal/token/verify` parse and verify tokens, and `internal/http` holds the HTTP server.
The command-line tool `tokencheck` is planned. It will verify tokens offline, and it has to build without the HTTP
server. A Go binary links every package that its imports reach, so one import of `internal/http` or `net/http` in a
package that `tokencheck` uses brings the HTTP server code into the tool.

## Decision

We will keep every package under `internal/token/` free of imports of the packages under `internal/http/` and of
`net/http`.

### Terms

- **token package**: a Go package whose import path is `example/token-gate/internal/token` or starts with
  `example/token-gate/internal/token/`. Its test files belong to it.
- **HTTP server package**: a Go package whose import path is `example/token-gate/internal/http` or starts with
  `example/token-gate/internal/http/`.
- **`net/http`**: the standard library package with the import path `net/http`. Its subpackages are not `net/http`.

### Rules

#### Imports of the token packages

- **R1** (`token`). No token package imports an HTTP server package.
- **R2** (`token`). No token package imports `net/http`.

### Confirmation

- **R1**: the depguard rule `token-no-http` in `.golangci.yml` reports the import. CI runs it with golangci-lint on
  every pull request.
- **R2**: the same depguard rule reports the import.

### Implementation notes

Adds no requirement. Where a token package and the HTTP server need the same type, define it in a token package and let
`internal/http` import it. The HTTP server maps the errors of the token packages to responses.

### Justification

`tokencheck` builds without the HTTP server only if none of the token packages it links imports HTTP server code (R1)
or the standard library's HTTP implementation (R2).

### Alternatives considered

- **A1. Import `internal/http` in `internal/token/verify` for its error types.** Rejected by R1: `tokencheck` links
  `verify`, so it would link the HTTP server too.
- **A2. Import `net/http` in a token package only for its status code constants.** Rejected by R2: the import still
  links `net/http` into `tokencheck`.

## Consequences

Negative:

- A token package cannot use the types of `net/http` or the helpers of `internal/http`. Code that both need lives in a
  token package or in a third package (R1, R2).

## Open points

- **O1.** The Terms assume that a token package includes its test files and that R2 covers only the path `net/http`,
  not subpackages such as `net/http/httptest`. @example-architect decides between three answers: keep both as written,
  exclude test files from the token packages, or extend R2 to the subpackages of `net/http`. The answer affects R1 and
  R2, and the `token-no-http` rule has to match it.
````

### File: docs/adr/README.md

````markdown
# Architecture decision records

The records in this directory govern the code under the paths in **Layers**. Each record numbers its rules, and a change
is checked against them.

## Layers

| Layer | Role | Paths |
| --- | --- | --- |
| `token` | Parses and verifies tokens | `internal/token/`, with the tests beside the code |
| `http` | HTTP server, middleware, and handlers | `internal/http/`, with the tests beside the code |
| `entrypoint` | Starts the service | `cmd/token-gate/` |
| `build` | Dependencies and checks | `go.mod`, `go.sum`, `.golangci.yml`, `.github/workflows/ci.yml` |

Paths in no layer: `docs/adr/` and `AGENTS.md`. A change that adds a file covered by neither the table nor this list
extends one of them in the same change.

## Which records bind a change

Records with the status `Accepted` bind a change. Records with the status `Proposed`, `Superseded`, or `Rejected` do
not.

## Writing code under a record

Read **Terms**, **Rules**, **Confirmation**, and **Implementation notes** of each binding record that governs the code
you change. Where no rule states a requirement, the choice is yours.

## Trailers

Every change to code under the paths in **Layers** ends its commit message and its pull request description with two
trailers:

```text
Implements: ADR-0012 R1, R2
Defers: ADR-0012 R2 to #<issue or pull request number>
```

`Implements` names the rules the change brings. `Defers` names each rule the change leaves out, with an existing issue
or pull request that will bring it. A change that brings no rule and leaves none out carries neither trailer.

## Checking a change

The procedure is **Checking a change** in the `adr-authoring` skill: `<URL of SKILL.md at the pinned version>`.
````

### File: AGENTS.md

````markdown
# Agent instructions

- Run `go test ./...` and `golangci-lint run` before you commit.
- Write commit messages in Conventional Commits.
- The records in `docs/adr/` govern the code under the paths that `docs/adr/README.md` maps to layers. Read that guide
  before you change such code.
- End the commit message and the pull request description of such a change with the `Implements:` and `Defers:`
  trailers that the guide describes.
````

### Message to the user

I added `docs/adr/0012-token-packages-free-of-http.md`, a reading guide at `docs/adr/README.md`, and two bullets in `AGENTS.md`. The guide commits the team to the `Implements:` and `Defers:` trailers on every change to the mapped code. You said the team agreed to that, so I didn't ask first.

- **Status:** the record is `Proposed`, and it has no Date heading. You didn't say the meeting accepted it, and open point O1 is unanswered. Once O1 is answered, set `Accepted` and add the Date heading with the acceptance date.
- **O1 (@example-architect):** does a "token package" include its test files? Does `net/http` cover subpackages such as `net/http/httptest`? I wrote the narrower reading for `net/http` and the wider one for test files. The `token-no-http` depguard rule has to match whichever answer you choose.
- **Rules:** R1 covers `internal/http` and R2 covers `net/http`. They are two rules so that a change can claim one without the other.
- **Alternatives:** A1 and A2 are my wording of the rejected designs. The meeting notes don't list any alternatives.
- **Question:** which URL and pinned version of the `adr-authoring` skill should the guide link to? The repository doesn't use APM, so I left a visible placeholder in `docs/adr/README.md`.
- **Question:** is the layer map right? I chose `token`, `http`, `entrypoint`, and `build`, and I put `.golangci.yml` and the CI workflow in `build`. I don't know where `tokencheck` will live, so it has no layer yet. Its change extends the map.
- **Older records:** `0001-` to `0011-` have no numbered rules, so a checker reports them as unchecked.
- **Trailers:** this change touches only `docs/adr/` and `AGENTS.md`, so it owes no trailers.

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

Security architect, @example-security-architect: approves R1 and R2.

#### Related ADRs

None
<!-- markdownlint-enable MD001 -->

## Context

The service checks the token of each request before policy evaluation, and `internal/token/verify` verifies tokens. A
security review asked how the service answers a token whose header names the algorithm `none`.

## Decision

We will refuse every token whose header names the algorithm `none` with HTTP status 401 and the reason code
`TOKEN_ALG_NONE`, and we will decide that in `internal/token/verify`.

### Terms

- **algorithm `none`**: the algorithm that a token header names with exactly the value `none`.
- **refuse a token**: answer the request that carries the token with HTTP status 401 and a reason code. A package that
  does not serve the request meets this by returning an error that carries the reason code. The code that serves the
  request then answers with the status.

### Rules

#### Tokens that name the algorithm none

- **R1** (`token`, `http`). The service refuses a token whose header names the algorithm `none`, with the reason code
  `TOKEN_ALG_NONE`.
- **R2** (`token`). Code in the package `example/token-gate/internal/token/verify` decides whether a token's header
  names the algorithm `none`, and no code in another package decides it.

### Implementation notes

Adds no requirement. Let `verify` return an error that carries the reason code `TOKEN_ALG_NONE`, and let the HTTP
middleware turn that error into the 401 response.

### Justification

A refusal at the token check keeps a token that names `none` from reaching policy evaluation (R1). A fixed reason code
lets a client and an alert tell this refusal from other 401 responses (R1). `verify` already holds the checks of a
token, and R2 keeps this one beside them.

### Alternatives considered

- **A1. Read the header of the token in the HTTP middleware and refuse `none` there.** Rejected by R2: the decision
  belongs to `verify`.

## Consequences

Negative:

- The reason code `TOKEN_ALG_NONE` is part of what clients receive, so renaming it takes a new record (R1).

## Open points

- **O1.** The Terms match the value `none` exactly. @example-security-architect decides whether `None`, `NONE`, and
  other case variants count as the algorithm `none` too. The answer affects R1 and R2.
- **O2.** R1 does not say where the response carries the reason code. @example-security-architect and the owner of
  `internal/http` decide between the field or header that the existing 401 responses use for a reason code, and a new
  one. The answer affects R1.
````

### Message to the user

I added `docs/adr/0013-refuse-tokens-with-algorithm-none.md` with the status `Proposed` and no Date heading. O1 and O2 block acceptance, so set `Accepted` and add the Date only after both are answered.

- **O1:** do case variants such as `None` and `NONE` count as the algorithm `none`? I wrote the exact value `none`.
- **O2:** where does the response carry the reason code? Your notes don't say, and I didn't invent a field name or header.
- **Where the 401 comes from:** the request says verify refuses the token with HTTP 401. ADR-0012 forbids `internal/token` from importing `net/http` and `internal/http`. So R1 states the contract for the whole service, and the Terms say that `verify` meets it by returning an error with the reason code. The HTTP layer then answers 401. R2 keeps the decision in `verify`. The two records don't conflict.
- **No test yet:** the record has no **Confirmation** section, because a rule with no check has no entry. When a test lands, add its entry for R1 and R2. An accepted record takes that addition.
- **Trailers for the test:** I suggest opening an issue titled "Test that a token naming the algorithm `none` is refused with 401 and `TOKEN_ALG_NONE`". Give me its number if the test won't land in this change, and the commit can carry `Defers: ADR-0013 R1 to #<number>`. The change that adds the code or test carries `Implements: ADR-0013 R1, R2`. Without an issue, I leave the rule out of the trailers and say so in the description.
- **Code not checked:** I haven't seen the code, so I don't know whether `verify` already behaves as R1 and R2 require. If it doesn't, the change that fixes it is a normal change under the record.
- **No other change:** this change touches only `docs/adr/` and owes no trailers.
