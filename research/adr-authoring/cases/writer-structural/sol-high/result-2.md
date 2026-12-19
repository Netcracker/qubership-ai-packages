## Request 1

### File: docs/adr/0012-http-independent-token-packages.md

````markdown
# Keep token packages independent of HTTP

## Status

Accepted

<!-- markdownlint-disable MD001 -->
#### Date

TBD

#### Owner

@example-architect

#### Participants and approvers

@example-architect (architect, approver)
<!-- markdownlint-enable MD001 -->

## Context

The service parses and verifies tokens before policy evaluation. The team plans to add a command-line tool,
`tokencheck`, for offline token verification.

### Goals

- **G1**. Build `tokencheck` without the HTTP server.

## Decision

We will keep token packages independent of the HTTP packages and the Go standard library package `net/http`.

### Terms

- **Token package**: any Go package under `internal/token/`, including its subdirectories and test packages.
- **HTTP package**: any Go package with the import path `example/token-gate/internal/http` or an import path
  starting with `example/token-gate/internal/http/`.

### Rules

#### Package imports

- **R1** (`token`). No token package imports an HTTP package.
- **R2** (`token`). No token package imports `net/http`.

### Confirmation

- **R1**: the `token-no-http` depguard rule in [`.golangci.yml`](../../.golangci.yml) rejects imports of HTTP
  packages from token packages.
- **R2**: the same depguard rule rejects imports of `net/http` from token packages.

The [CI workflow](../../.github/workflows/ci.yml) runs golangci-lint on every pull request.

### Implementation notes

Adds no requirement. Define token verification results and errors in the token packages. Map those results to HTTP
responses in the HTTP packages (R1, R2).

### Justification

Separating token verification from HTTP lets the service and `tokencheck` reuse the token packages (G1).
R1 prevents dependencies on the service's HTTP server, and R2 prevents dependencies on the standard library's
HTTP package.

### Alternatives considered

- **A1. Import HTTP packages from token packages.** This introduces a dependency on the service's HTTP server
  and conflicts with G1 (R1).
- **A2. Use `net/http` types in token packages.** This introduces an HTTP dependency into the offline tool
  (R2).

## Consequences

Negative:

- Adding a token verification failure that needs an HTTP response may require changes in both packages to map
  the failure to the response.

Follow-ups:

- Build the planned `tokencheck` command using the token packages.
````

### File: docs/adr/README.md

````markdown
# Architecture decision records

## Layers

| Layer | Role | Paths |
| --- | --- | --- |
| `token` | Token parsing and verification | `internal/token/` |
| `http` | HTTP server, middleware, and handlers | `internal/http/` |
| `command` | Service entry point | `cmd/token-gate/` |
| `build` | Dependencies, lint configuration, and CI | `go.mod`, `go.sum`, `.golangci.yml`, `.github/workflows/ci.yml` |

Directory paths include their subdirectories. Tests belong to the layer of the code they test.

The following paths belong to no layer:

- `docs/adr/`
- `AGENTS.md`

When adding a file outside these paths, extend the layer map or the list of paths belonging to no layer.

## Binding records

Records with status `Accepted` govern changes. Records with status `Proposed`, `Rejected`, or `Superseded`
do not bind changes.

Before changing code, read the **Terms**, **Rules**, **Confirmation**, and **Implementation notes** of the records
that govern the affected layers. Implementation choices that no rule specifies are yours to make.

For accepted records without numbered rules, follow their **Decision** section. The numbered-rule check reports
these records as unchecked.

## Change trailers

End the commit message and pull request description for changes to governed code with the applicable trailers:

```text
Implements: ADR-NNNN Rn
Defers: ADR-NNNN Rn to #<issue-or-pull-request-number>
```

- `Implements` names rules that the change implements in full.
- `Defers` names rules whose implementation remains incomplete and identifies the existing issue or pull request
  that will complete them.

If a deferred rule has no issue or pull request yet, request one and identify the outstanding rule in the pull
request description. Omit that rule from the trailers until a target exists.

For a pull request with several commits, each commit declares its own rules, and the pull request description
declares the rules for the complete change.

A change that implements no new rule and defers none needs neither trailer.

## Checking changes

[Checking a change](<PINNED_ADR_AUTHORING_SKILL_URL#checking-a-change>)
````

### File: AGENTS.md

````markdown
# Agent instructions

- Run `go test ./...` and `golangci-lint run` before you commit.
- Write commit messages in Conventional Commits.

The architecture decision records govern code under the paths mapped in [docs/adr/README.md](docs/adr/README.md).
Read the guide before changing that code. End the commit message and pull request description with the applicable
`Implements:` and `Defers:` trailers as described in the guide.
````

### Message to the user

ADR-0012 records both import restrictions as accepted decisions and identifies the existing depguard check as confirmation. The reading guide and agent instructions establish the agreed trailer convention.

What date did the architect approve the decision, and which version-pinned URL should the reading guide use for the ADR authoring skill's **Checking a change** section? Both values have placeholders.

## Request 2

### File: docs/adr/0013-reject-algorithm-none.md

````markdown
# Reject tokens that declare the algorithm `none`

## Status

Accepted

<!-- markdownlint-disable MD001 -->
#### Date

TBD

#### Owner

@example-security-architect

#### Participants and approvers

@example-security-architect (security architect, approver)

#### Related ADRs

- [ADR-0012 — Keep token packages independent of HTTP](0012-http-independent-token-packages.md)
<!-- markdownlint-enable MD001 -->

## Context

The service verifies each request's token before policy evaluation. The algorithm `none` indicates a token without
a cryptographic signature.

## Decision

We will reject tokens that declare the algorithm `none` during token verification and report the rejection to
HTTP clients.

### Terms

- **Declared algorithm**: the algorithm name in a token's header.

### Rules

#### Rejection of unsigned tokens

- **R1** (`token`, `http`). When a token's declared algorithm is `none`, the verifier in `internal/token/verify`
  rejects the token and returns a failure that identifies the reason for rejection. The HTTP server responds to
  a request with that token with HTTP 401 and reason code `TOKEN_ALG_NONE`.

### Implementation notes

Adds no requirement. Use a token verification error that identifies the disallowed algorithm and map it to the
HTTP status and reason code in the HTTP server (R1).

### Justification

A token that declares `none` provides no signature to verify. Rejecting it prevents acceptance without
cryptographic verification (R1).

Putting the check in the verifier lets the planned `tokencheck` command reuse the same check (R1, ADR-0012 G1).

### Alternatives considered

- **A1. Accept tokens that declare `none`.** This permits tokens without cryptographic signatures and conflicts
  with R1.

## Consequences

Negative:

- Clients using tokens that declare `none` need to obtain tokens that use an accepted algorithm (R1).
````

### Message to the user

ADR-0013 records the accepted security decision as one rule spanning the token and HTTP layers.

I recommend adding a verifier test for the rejection and an HTTP test confirming both HTTP 401 and `TOKEN_ALG_NONE`. Once those tests land, add them to the record's **Confirmation** section.

What date did the security architect approve the decision? Can you open an issue for adding test coverage for ADR-0013 R1?
