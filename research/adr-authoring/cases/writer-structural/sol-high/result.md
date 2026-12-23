## Request 1

### File: docs/adr/0012-keep-token-packages-independent-of-http.md

````markdown
# Keep token packages independent of HTTP

## Status

Accepted

<!-- markdownlint-disable MD001 -->
#### Date

2026-12-19

#### Owner

@example-architect

#### Participants and approvers

Architect @example-architect approved this decision.
<!-- markdownlint-enable MD001 -->

## Context

The service parses and verifies tokens in packages under `internal/token/`.
The team plans a command-line tool, `tokencheck`, for offline token verification.

### Goals

- **G1**. Build `tokencheck` without the HTTP server.

## Decision

We will keep token packages free of imports from the HTTP server packages and `net/http`.

### Terms

- **Token package** means a Go package in `internal/token/` or any of its subdirectories, including test packages.
- **HTTP server package** means a Go package whose import path is `example/token-gate/internal/http` or starts with `example/token-gate/internal/http/`.

### Rules

#### Package imports

- **R1** (`token`). No token package imports an HTTP server package or `net/http`.

### Confirmation

- **R1**. The depguard rule `token-no-http` in [`.golangci.yml`](../../.golangci.yml) checks both import restrictions.
  The [CI workflow](../../.github/workflows/ci.yml) runs golangci-lint on every pull request.

### Justification

R1 prevents token packages from acquiring direct dependencies on the HTTP server packages or `net/http`.
This lets `tokencheck` reuse the token parsing and verification code (G1).

### Alternatives considered

- **A1. Allow token packages to import HTTP server packages and `net/http`.** R1 excludes this design because it permits direct HTTP dependencies in the packages that `tokencheck` needs (G1).

## Consequences

Negative:

- HTTP-specific types from the prohibited packages cannot be used in token packages (R1).
  HTTP callers must translate token verification results into HTTP responses.
````

### File: docs/adr/README.md

````markdown
# Architecture decision records

## Layers

| Layer | Repository paths |
| --- | --- |
| `token` | `internal/token/` |
| `http` | `internal/http/` |
| `command` | `cmd/` |
| `build` | `go.mod`, `go.sum`, `.golangci.yml`, `.github/workflows/` |

Tests beside their packages belong to the same layer as the packages.

`docs/adr/` and `AGENTS.md` belong to no layer.

When adding a file outside these paths, extend the layer map or the list of paths that belong to no layer.

## Applicable records

Records with the status `Accepted` bind changes. Records with the status `Proposed`, `Rejected`, or `Superseded` do not bind changes.

Before changing code, read the following sections of the records that govern the affected layers.

- Terms
- Rules
- Confirmation
- Implementation notes

You may choose any implementation detail that the rules leave open.

## Change trailers

End each commit message and pull request description for governed code with these trailers when the change implements or defers rules.

```text
Implements: ADR-NNNN Rn, Rm
Defers: ADR-NNNN Rn to #<issue or pull request number>
```

List all rules whose cases the change implements under `Implements`.
Under `Defers`, list rules whose implementation requires further work, including an existing issue or pull request for each rule.

If a rule has no issue or pull request for the remaining work, ask for an issue and identify the outstanding rule in the pull request description until one exists.

Each commit lists the rules covered by that commit. The pull request description covers the entire change.

Omit both trailers when the change implements and defers no rules.

## Checking a change

Follow the [Checking a change](<PINNED_ADR_AUTHORING_SKILL_URL#checking-a-change>) procedure from the pinned version of the `adr-authoring` skill.
````

### File: AGENTS.md

````markdown
# Agent instructions

- Run `go test ./...` and `golangci-lint run` before you commit.
- Write commit messages in Conventional Commits.

The architecture decision records govern code under the paths mapped in the [ADR reading guide](docs/adr/README.md).
Read the guide before changing that code. End commit messages and pull request descriptions with the `Implements:` and `Defers:` trailers as specified in the guide.
````

### Message to the user

ADR-0012 records the approved import boundary and identifies the existing CI check that confirms it. The reading guide and agent instructions establish the agreed trailer convention.

The eleven earlier records will be reported as unchecked because they have no numbered rules.

I used December 19, 2026, as the acceptance date.

Which pinned GitHub URL for the ADR authoring skill should replace `PINNED_ADR_AUTHORING_SKILL_URL` in the reading guide before merge?

## Request 2

### File: docs/adr/0013-refuse-tokens-with-algorithm-none.md

````markdown
# Refuse tokens with algorithm `none`

## Status

Accepted

<!-- markdownlint-disable MD001 -->
#### Date

2026-12-19

#### Owner

@example-security-architect

#### Participants and approvers

Security architect @example-security-architect approved this decision.
<!-- markdownlint-enable MD001 -->

## Context

The service checks each request token before policy evaluation.
The algorithm `none` denotes an unsigned token.

## Decision

We will refuse tokens whose header names the algorithm `none`.

### Terms

- **Token verifier** means the Go package `internal/token/verify`.

### Rules

#### Token refusal

- **R1** (`token`, `http`). The token verifier refuses a token whose header names the algorithm `none` with reason code `TOKEN_ALG_NONE`.
  The HTTP server reports that refusal with status 401 and the same reason code.

### Implementation notes

Adds no requirement. Use a verification error or result that carries the reason code.
The HTTP server can map that result to the response.

### Justification

Refusing the algorithm `none` prevents unsigned tokens from passing the algorithm check (R1).
The reason code lets callers identify the cause of the refusal.

### Alternatives considered

- **A1. Permit tokens with algorithm `none` to pass the algorithm check.** R1 excludes this design because the tokens provide no cryptographic signature to verify.

## Consequences

Negative:

- Clients and test fixtures that rely on unsigned tokens need signed replacements to pass verification (R1).
````

### Message to the user

ADR-0013 records the approved refusal behavior across the token verification and HTTP layers. I used December 19, 2026, as the acceptance date.

I recommend adding a verifier test for the refusal and an HTTP test for status 401 and `TOKEN_ALG_NONE`. Their names can be added to the ADR's Confirmation section once the tests land.
