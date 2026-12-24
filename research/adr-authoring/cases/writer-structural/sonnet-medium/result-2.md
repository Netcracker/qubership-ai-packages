## Request 1

### File: docs/adr/0012-token-packages-without-http.md

````markdown
# Keep the token packages free of `net/http` and `internal/http` imports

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
and its handlers. A planned command-line tool, `tokencheck`, will verify tokens offline.

### Goals

- **G1**. `tokencheck` builds without the HTTP server.

## Decision

We will keep every package under `internal/token/` free of imports of `net/http` and of packages under
`internal/http/`.

### Terms

- **token package**: a Go package in `internal/token/` or in a directory below it.
- **HTTP server package**: a Go package in `internal/http/` or in a directory below it.
- **import**: an import declaration in a Go file of a package, test files included. O1 asks whether the word also
  covers indirect imports.

### Rules

#### Imports of the token packages

- **R1** (`token`). No token package imports an HTTP server package.
- **R2** (`token`). No token package imports `net/http`.

### Confirmation

- **R1**: the depguard rule `token-no-http` in `.golangci.yml`, which golangci-lint runs on every pull request
  (`.github/workflows/ci.yml`).
- **R2**: the same depguard rule, `token-no-http`.

### Implementation notes

Adds no requirement. Return verification results as Go values and errors from the token packages, and map them to HTTP
responses in `internal/http/`.

## Consequences

Negative:

- A token package cannot use what `net/http` declares, such as its status constants. Code outside the token packages
  has to translate a verification result into an HTTP response. This cost keeps the HTTP server out of `tokencheck`
  (G1).

## Open points

- **O1.** Do R1 and R2 also forbid indirect imports, where a token package imports a package that in turn imports
  `net/http` or an HTTP server package? The answers under consideration are direct imports only, which depguard checks,
  or indirect imports too, which needs a check of the dependency graph, such as one based on `go list -deps`.
  @example-architect decides. Affects R1 and R2.
````

### File: docs/adr/README.md

````markdown
# Architecture decision records

Every change to code under the paths in [Layers](#layers) ends its commit message and its pull request description
with the [trailers](#trailers).

## Layers

| Layer        | Role                                          | Paths              |
| ------------ | --------------------------------------------- | ------------------ |
| `token`      | Parses and verifies tokens                    | `internal/token/`  |
| `http`       | Runs the HTTP server, middleware, and handlers | `internal/http/`   |
| `entrypoint` | Starts the service                            | `cmd/token-gate/`  |

These paths belong to no layer: `docs/`, `.github/`, `AGENTS.md`, `.golangci.yml`, `go.mod`, and `go.sum`.

A test beside its code belongs to the layer of that code. If your change adds a file that neither the table nor the
list covers, extend one of them.

## Which records bind a change

`Accepted` records bind a change. `Proposed`, `Superseded`, and `Rejected` records do not.

## What to read before you change code

In each record that governs the code, read **Terms**, **Rules**, **Confirmation**, and **Implementation notes**.
Anything that no rule states is your choice.

## How to cite a rule

In code comments, documentation, and descriptions, write the record and the number: `ADR-0012 R1`. Give each rule of a
series its own full address, such as `ADR-0012 R1 and ADR-0012 R2`, and do not write a range. Keep each address on one
line. Cite other numbered elements, such as goals and open points, the same way.

## Trailers

`Implements:` names the rules that your change brings. `Defers:` names each rule that your change leaves out, with the
issue or pull request that will bring it:

```text
Implements: ADR-0012 R1
Defers: ADR-0012 R2 to #<issue number>
```

- Claim a rule under `Implements:` only if your change brings every case of it. Otherwise, name it under `Defers:`.
- A `Defers:` target must exist. If there is no issue yet, ask for one to be opened. Without an issue, leave the rule
  out of the trailer and state in the pull request description that it waits for a change with no issue.
- If a change brings no rule and leaves none out, such as a refactoring, it has neither trailer.
- You can name a rule of a `Proposed` record, because code can land before its record is accepted.
- In a pull request with several commits, each commit carries the trailers for its own part, and the description
  carries them for the whole change.

## How a change is checked

A change is checked as the "Checking a change" section of the `adr-authoring` skill describes:
`<link to the adr-authoring SKILL.md>`.
````

### File: AGENTS.md

````markdown
# Agent instructions

- Run `go test ./...` and `golangci-lint run` before you commit.
- Write commit messages in Conventional Commits.

The records in `docs/adr/` govern the code under the paths that `docs/adr/README.md` maps. Read that guide before you
change this code. End the commit message and the pull request description with the `Implements:` and `Defers:` trailers
as the guide describes.
````

### Message to the user

I wrote ADR-0012 as `Proposed`, added the reading guide, and added a paragraph to `AGENTS.md`.

**Questions**

1. **Do ADR-0012 R1 and ADR-0012 R2 cover indirect imports?** depguard checks only direct ones. A token package could still pull in `net/http` through another package or a dependency, and `tokencheck` would then link it. This is ADR-0012 O1, and it blocks acceptance.
2. **What link should the guide use for the `adr-authoring` skill?** Replace `<link to the adr-authoring SKILL.md>` with the skill's GitHub URL at the version you pin, before you merge.
3. **Has @example-architect signed off?** Once they have and ADR-0012 O1 is closed, set the status to `Accepted` and add the date. Until then, the record binds no change under the guide, although CI still runs the lint rule.

**Check in `.golangci.yml`, which I could not see**

- `token-no-http` applies to test files and to subdirectories of `internal/token/`.
- It denies `example/token-gate/internal/http` and the packages below it.
- A depguard `net/http` entry without a trailing `$` also rejects packages such as `net/http/httptest`. That is stricter than ADR-0012 R2.

The guide's layers cover only the paths I know about, so add any others. ADR-0001 to ADR-0011 have no numbered rules, so a check reports the accepted ones as unchecked.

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

The service checks the token of each request before policy evaluation. In JSON Web Algorithms (RFC 7518, section 3.6),
the algorithm `none` marks a token that has no signature.

## Decision

We will refuse every token whose header names the algorithm `none`.

### Rules

#### Token verification

- **R1** (`token`, `http`). `internal/token/verify` refuses a token whose header names the algorithm `none`, in any
  letter case, with the reason code `TOKEN_ALG_NONE`. The service responds to a request that carries such a token with
  HTTP 401 and that reason code.

### Implementation notes

Adds no requirement. Return an error that carries the reason code from `internal/token/verify`, and map it to the HTTP
response in `internal/http/`. Test `none`, `None`, and `NONE` in `internal/token/verify`, and test the status and reason
code of the response in `internal/http/`.

## Open points

- **O1.** Does the refusal in R1 cover other letter cases, such as `None` and `NONE`? R1 assumes that it does. The other
  answer is that R1 covers only the exact value `none`. @example-security-architect decides. Affects R1.
````

### Message to the user

I wrote ADR-0013 as `Proposed`. The reading guide and `AGENTS.md` need no change.

**Questions**

1. **Should `None` and `NONE` be refused with `TOKEN_ALG_NONE` too?** I assumed yes, so that a change of letter case does not get past the check. This is ADR-0013 O1, and it blocks acceptance.
2. **Has @example-security-architect signed off?** Once they have and ADR-0013 O1 is closed, set the status to `Accepted` and add the date.

**No test yet:** ADR-0013 therefore has no **Confirmation** section. I have not seen the code, so I don't know whether it already meets ADR-0013 R1. When tests land, you can add them under **Confirmation**, even after the record is accepted.

This change only adds a record, so it needs no trailers. The change that brings the check and the 401 response should end with `Implements: ADR-0013 R1`.
