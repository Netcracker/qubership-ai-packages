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

Architect, @example-architect (approves R1 and R2)
<!-- markdownlint-enable MD001 -->

## Context

The token packages parse and verify tokens. The HTTP server uses those
packages to check requests before policy evaluation. A command-line
verification tool, `tokencheck`, is planned.

### Goals

- **G1**. Build `tokencheck` for offline token verification without building
  the HTTP server.

## Decision

We will keep the token packages free of imports from the HTTP packages
and `net/http`.

### Terms

- **Token package**: a Go package whose source directory is `internal/token`
  or any of its subdirectories, including test packages.
- **HTTP package**: a Go package with the import path
  `example/token-gate/internal/http` or an import path starting with
  `example/token-gate/internal/http/`.

### Rules

#### Package imports

- **R1** (`token`). No token package may import an HTTP package.
- **R2** (`token`). No token package may import `net/http`.

### Confirmation

- **R1**: the `depguard` rule `token-no-http` in `.golangci.yml` rejects
  imports from HTTP packages.
- **R2**: the same `depguard` rule rejects imports of `net/http`.

The CI workflow runs golangci-lint on every pull request.

### Implementation notes

Adds no requirement. Return verification results and errors from token
packages using their own types. Map those results to HTTP responses in
the HTTP packages.

### Justification

Importing an HTTP package adds service-specific HTTP code to the build
(R1). Importing `net/http` adds the standard library's HTTP package to
the build (R2). Avoiding both imports supports offline verification (G1).

### Alternatives considered

- **A1. Allow token packages to import HTTP packages.** This would couple
  offline verification to the HTTP server (R1, G1).
- **A2. Allow token packages to use `net/http` for status code constants.**
  This would introduce an HTTP dependency into token verification
  (R2, G1).

## Consequences

Negative:

- Sharing helpers between token and HTTP packages may require moving
  those helpers into packages independent of HTTP.
````

### File: docs/adr/README.md

````markdown
# Architecture decision records

## Layers

| Layer | Responsibility | Paths |
| --- | --- | --- |
| `token` | Token parsing and verification | `internal/token/` |
| `http` | HTTP server, middleware, and handlers | `internal/http/` |
| `command` | Service and command-line entry points | `cmd/` |
| `build` | Dependencies, linting, and CI | `go.mod`, `go.sum`, `.golangci.yml`, `.github/workflows/ci.yml` |

Tests belong to the layer of the code they test.

The paths `docs/adr/` and `AGENTS.md` belong to no layer.

When adding a path that this guide does not cover, extend the layer map
or the list of paths outside the layers.

## Binding records

Records with status `Accepted` govern changes to code. Records with
status `Proposed`, `Rejected`, or `Superseded` do not bind changes.

Accepted records without numbered rules are reported as unchecked
during rule-by-rule checks.

Before changing code, identify the records that govern the affected
layers and read their **Terms**, **Rules**, **Confirmation**, and
**Implementation notes**. Implementation choices that no applicable
rule constrains belong to the implementer.

## Change trailers

End commit messages and pull request descriptions for governed code
changes with these trailers where applicable.

- `Implements: ADR-NNNN Rn` identifies rules that the change implements
  in full.
- `Defers: ADR-NNNN Rn to #<issue-or-pr-number>` identifies rules whose
  implementation is deferred to an existing issue or pull request.

A rule that the change implements only in part belongs under `Defers`.

When a deferred rule has no issue or pull request, request an issue and
identify the outstanding rule in the pull request description.

Each commit lists the rules for its own changes. The pull request
description lists the rules for the entire change.

Omit the trailers when the change implements and defers no rules.

## Checking changes

Follow [Checking a change](<ADR_AUTHORING_SKILL_URL#checking-a-change>)
to evaluate changes against the binding records.
````

### File: AGENTS.md

````markdown
# Agent instructions

- Run `go test ./...` and `golangci-lint run` before you commit.
- Write commit messages in Conventional Commits.

Architecture decision records govern code under the paths mapped in
[the ADR reading guide](docs/adr/README.md). Read the guide before
changing that code, and end commit messages and pull request descriptions
with the `Implements:` and `Defers:` trailers where applicable.
````

### Message to the user

ADR-0012 records the approved import restrictions and identifies the existing depguard check for both rules. The reading guide and agent instructions establish the agreed trailer convention.

I used December 19, 2026 as the acceptance date. Can you confirm that date and provide the permanent, version-specific URL for the `adr-authoring` skill to complete the reading guide's link?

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

Security architect, @example-security-architect (approves R1)
<!-- markdownlint-enable MD001 -->

## Context

The service verifies tokens before policy evaluation. The algorithm
`none` denotes a token without a cryptographic signature.

## Decision

We will refuse tokens whose header names the algorithm `none`.

### Rules

#### Token verification

- **R1** (`token`, `http`). When a token's header names the algorithm
  `none`, the verification package (`internal/token/verify`) must refuse
  the token with reason code `TOKEN_ALG_NONE`. For an HTTP request,
  the server must return HTTP 401 with that reason code.

### Implementation notes

Adds no requirement. Represent the refusal as a verification failure
carrying the reason code. Map that failure to an HTTP status in the
HTTP layer.

### Justification

Refusing tokens with algorithm `none` prevents unsigned tokens from
passing verification on that basis. A distinct reason code allows
callers to identify the refusal (R1).

### Alternatives considered

- **A1. Accept tokens with algorithm `none` when their other checks
  pass.** This would permit tokens without a verified signature to
  pass verification (R1).

## Consequences

Negative:

- Clients that use unsigned tokens must obtain tokens with a supported
  signing algorithm before they can make authenticated requests.
````

### Message to the user

ADR-0013 records the approved refusal behavior across the token verification and HTTP layers.

I recommend adding a verification test for `TOKEN_ALG_NONE` and an HTTP test for the 401 response and reason code. Once those tests land, the ADR's Confirmation section can reference them.

Can you confirm December 19, 2026 as the acceptance date?
