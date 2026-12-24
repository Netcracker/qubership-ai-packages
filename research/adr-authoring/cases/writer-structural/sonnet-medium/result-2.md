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

Architect: @example-architect, approves the record

#### Related ADRs

None
<!-- markdownlint-enable MD001 -->

## Context

The packages under `internal/token/` parse and verify tokens. `internal/http/` holds the HTTP server, its middleware,
and its handlers. The team plans a command-line tool, `tokencheck`, that verifies tokens offline.

### Goals

- **G1**. `tokencheck` verifies tokens offline and builds without the HTTP server.

## Decision

We will keep the token packages free of imports of the HTTP server packages and of `net/http`.

### Terms

- **token package**: a Go package in `internal/token/` or in a directory below it, including its test files.
- **HTTP server package**: a Go package in `internal/http/` or in a directory below it.

### Rules

#### Imports

- **R1** (`token`). No token package imports an HTTP server package.
- **R2** (`token`). No token package imports `net/http`.

### Confirmation

- **R1**: the depguard rule `token-no-http` in `.golangci.yml`, which golangci-lint runs on every pull request.
- **R2**: the same depguard rule.

## Consequences

Negative:

- A token package cannot use `net/http` to fetch data, such as a key set from a URL (R2). Code outside the token
  packages has to fetch the data and pass it in.
- R1 and R2 cover direct imports only. A token package can still depend on the HTTP server through a third package that
  imports it, which works against G1.
````

### File: docs/adr/README.md

````markdown
# Architecture decision records

Read this page before you change code under the paths listed in [Layers](#layers).

## Layers

| Layer | Role | Paths |
| --- | --- | --- |
| `token` | Parses and verifies tokens | `internal/token/` |
| `http` | HTTP server, middleware, and handlers | `internal/http/` |
| `cmd` | Program entry points | `cmd/` |
| `build` | Dependencies, lint settings, and CI | `go.mod`, `go.sum`, `.golangci.yml`, `.github/workflows/` |

A test beside its code belongs to the layer of that code.

These paths belong to no layer: `docs/adr/` and `AGENTS.md`.

If you add a file that neither the table nor this list covers, extend one of them in the same change.

## Which records bind a change

- `Accepted` records bind.
- `Proposed`, `Rejected`, and `Superseded` records do not bind.
- A rule does not apply if its own record names it as replaced under **Related ADRs**. The replacing rule applies
  instead.

## What to read in a record

Read **Related ADRs**, **Terms**, **Rules**, **Confirmation**, and **Implementation notes**. Anything that no rule states
is your choice.

A record without numbered rules still binds when it is `Accepted`. Read its **Decision** section.

## How to cite a rule

In code comments, documentation, and descriptions, write the record and the number: `ADR-0012 R1`. Give each rule its
own address, as in `ADR-0012 R1 and ADR-0012 R2`. Do not write a range. Keep each address on one line.

Cite other numbered elements the same way, such as `ADR-0012 G1`.

## Trailers

A change to code that a binding record governs ends its commit message and its pull request description with these
trailers:

```text
Implements: ADR-0012 R1; ADR-0012 R2
Defers: ADR-0012 R2 to #208
```

The two lines show the syntax separately. One change does not both implement and defer the same rule.

- `Implements` names the rules that the change brings. It claims every case of each rule.
- `Defers` names each rule that the change leaves out, with the issue or pull request that will bring it. If the change
  brings only some cases of a rule, name the rule here.
- A `Defers` target must be an existing issue or pull request. Never use a placeholder. If none exists, ask the user to
  open an issue. Without an issue, leave the rule out of the trailers and say in the pull request description that it
  waits for a change that has no issue yet.
- In a pull request with several commits, each commit carries the trailers for its own part. The description carries
  them for the whole change.
- A change that brings no rule and leaves none out, such as a refactoring, carries neither trailer.
- The trailers can also name a rule of a `Proposed` record.

## Check a change

Follow "Checking a change" in the `adr-authoring` skill: `<link to the adr-authoring SKILL.md>`.
````

### File: AGENTS.md

````markdown
# Agent instructions

- Run `go test ./...` and `golangci-lint run` before you commit.
- Write commit messages in Conventional Commits.

## Architecture decision records

The records in `docs/adr/` govern the code under the paths that `docs/adr/README.md` maps. Read that guide before you
change this code. End the commit message and the pull request description of such a change with the `Implements:` and
`Defers:` trailers that the guide describes.
````

### Message to the user

I added ADR-0012, the reading guide, and a paragraph in `AGENTS.md`.

ADR-0012 is `Proposed`, so it does not bind changes yet. Once @example-architect approves it, set it to `Accepted` and add the date. The depguard check runs in CI either way.

Please answer or check the following:

1. **Where is the `adr-authoring` skill published?** Replace `<link to the adr-authoring SKILL.md>` in `docs/adr/README.md` before you merge.
2. **Should indirect imports be forbidden too?** As decided, ADR-0012 R1 and ADR-0012 R2 cover direct imports, which is what depguard checks. If `tokencheck` must never pull in the server, that needs a wider rule and a check of the dependency graph, such as one based on `go list -deps`.
3. **Does `token-no-http` match the rules exactly?** I have not seen `.golangci.yml`. Check that it covers test files. depguard also matches package paths by prefix unless an entry ends in `$`, so a `net/http` entry would reject `net/http/httptest` too. ADR-0012 R2 names only `net/http`. If you want its subpackages forbidden, change the rule before it is accepted.
4. **Is the layer map complete?** It covers only the paths I know about. Add any other files and directories in the repository.

## Request 2

### File: docs/adr/0013-refuse-alg-none.md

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

token-gate checks the token of each request before policy evaluation. The algorithm `none` marks a token that carries
no signature ([RFC 7518, section 3.6](https://www.rfc-editor.org/rfc/rfc7518#section-3.6)). A service that accepts such
a token accepts content that anyone can write.

## Decision

We will refuse every token whose header names the algorithm `none`.

### Rules

#### Token algorithm

- **R1** (`token`, `http`). When the header of a token names the algorithm `none`, in any letter case,
  `internal/token/verify` refuses the token with the reason code `TOKEN_ALG_NONE`. The HTTP server answers a request
  that carries such a token with status 401 and the reason code `TOKEN_ALG_NONE`.

### Implementation notes

Adds no requirement. Return an error that carries the reason code from `internal/token/verify`, and map that error to
status 401 in `internal/http/`. Test the verification with `none`, `None`, and `NONE`, and test the status and reason
code of the HTTP response.

## Open points

- **O1.** Does `none` match in any letter case, such as `None` or `NONE`? R1 assumes that it does. The alternative is
  that only the exact value `none` gets `TOKEN_ALG_NONE`. @example-security-architect decides. Affects R1.
````

### Message to the user

I added ADR-0013 as `Proposed`. The reading guide needs no change.

- **Question for @example-security-architect (ADR-0013 O1):** should `None`, `NONE`, and other spellings get the same refusal? I assumed yes, because a check for the exact string is easier to bypass. This open point blocks `Accepted`. Once it is settled, remove it, set the status to `Accepted`, and add the date.
- **No test covers the refusal yet.** ADR-0013 therefore has no **Confirmation** section, and nothing I have shows that the code meets ADR-0013 R1. I have not seen the code. I recommend opening an issue such as "Task: test that a token with algorithm `none` is refused with 401 and `TOKEN_ALG_NONE`". Add the tests to **Confirmation** when they land.
- **Until the record is accepted, ADR-0013 R1 does not bind changes.**
- **Earlier records:** I could not read `0001-` to `0010-`. Check them for a decision about refused tokens, status codes, or reason codes that conflicts with ADR-0013 R1.
