## Request 1

### File: docs/adr/0012-keep-http-imports-out-of-token-packages.md

````markdown
# Keep HTTP imports out of token packages

## Status

Accepted

<!-- markdownlint-disable MD001 -->
#### Owner

@example-architect

#### Participants and approvers

- Architect @example-architect approves R1.
<!-- markdownlint-enable MD001 -->

## Context

The service verifies request tokens before policy evaluation. The planned `tokencheck` command will reuse token verification to check tokens offline.

### Goals

- **G1**. Build `tokencheck` without the HTTP server.

## Decision

We will keep token packages free of direct imports of the service’s HTTP packages and the standard library’s `net/http` package.

### Terms

- A **token package** is a Go package in `internal/token/` or any of its subdirectories, including test packages.
- An **HTTP server package** has the import path `example/token-gate/internal/http` or an import path that starts with `example/token-gate/internal/http/`.

### Rules

#### Token package imports

- **R1** (`token`). A token package must not import an HTTP server package or `net/http`.

### Confirmation

The depguard rule `token-no-http` in `.golangci.yml` reports imports forbidden by R1. The workflow in `.github/workflows/ci.yml` runs golangci-lint on every pull request.

### Justification

An import from a package used by the verifier becomes a build dependency of `tokencheck`. R1 keeps the verifier from introducing the service’s HTTP packages or `net/http` through those imports (G1).

### Alternatives considered

- **A1. Allow the verifier to import HTTP packages for shared types.** Those imports would bring HTTP code into the `tokencheck` build even if it used only the types (R1, G1).

## Consequences

**Negative**

- The HTTP server may need to translate between its own types and the types exposed by token packages (R1).
````

### File: docs/adr/README.md

````markdown
# Read the architecture decision records

## Layers

| Layer | Paths |
| --- | --- |
| `token` | Token parsing and verification under `internal/token/`, including tests. |
| `http` | The HTTP server, middleware, and handlers under `internal/http/`, including tests. |
| `entrypoint` | The service entry point under `cmd/token-gate/`. |
| `build` | The Go module and build checks in `go.mod`, `go.sum`, `.golangci.yml`, and `.github/workflows/ci.yml`. |

`docs/adr/` and `AGENTS.md` belong to no layer. If you add a path the guide does not cover, add it to a layer or list it as belonging to no layer.

## Records that govern a change

`Accepted` records govern changes. `Proposed`, `Rejected`, and `Superseded` records are advisory or historical.

Before changing code, read **Terms**, **Rules**, **Confirmation**, and **Implementation notes** in the records that govern the affected layers. You can choose any implementation detail the rules leave open.

## Commit and pull request trailers

End the commit message and the pull request description with the applicable ADR trailers. Each commit lists its own rules, and the pull request description lists the rules for the whole change.

- Use `Implements: ADR-NNNN Rn` for each rule the change implements in full.
- Use `Defers: ADR-NNNN Rn to <issue or pull request>` for each rule the change leaves for an existing issue or pull request. This includes rules the change implements only in part.

If a deferred rule has no issue or pull request, name the rule in the pull request description and omit its trailer entry. If the change implements and defers no rules, omit both trailers.

## Review

Use the **Checking a change** section of the ADR authoring skill when reviewing a change.
````

### File: AGENTS.md

````markdown
# Agent instructions

- Run `go test ./...` and `golangci-lint run` before you commit.
- Write commit messages in Conventional Commits.

The ADRs govern code under the paths in the [ADR reading guide](docs/adr/README.md). Read the guide before changing that code. End the commit message and the pull request description with the `Implements:` and `Defers:` trailers as specified in the guide.
````

### Message to the user

ADR-0012 records the import boundary that CI already checks with `token-no-http`. The reading guide and `AGENTS.md` document the agreed trailer convention.

What date did the architect approve ADR-0012? Which pinned GitHub URL should the guide use for the ADR authoring skill’s **Checking a change** section?

## Request 2

### File: docs/adr/0013-reject-tokens-with-algorithm-none.md

````markdown
# Reject tokens that name the `none` algorithm

## Status

Accepted

<!-- markdownlint-disable MD001 -->
#### Owner

@example-security-architect

#### Participants and approvers

- Security architect @example-security-architect approves R1.
<!-- markdownlint-enable MD001 -->

## Context

The service checks request tokens before policy evaluation. The `none` algorithm indicates that the token carries no signature.

## Decision

We will reject tokens that name `none` and report the rejection to HTTP callers with a distinct reason code.

### Rules

#### Token verification and HTTP response

- **R1** (`token`, `http`). When a token’s header names `none`, `internal/token/verify` rejects the token and identifies the algorithm as the reason. For an HTTP request with that rejection, the server returns status `401` and reason code `TOKEN_ALG_NONE`.

### Justification

Rejecting `none` prevents a token that declares itself unsigned from passing verification (R1). The reason code lets HTTP callers distinguish this rejection from other authentication failures (R1).

### Alternatives considered

- **A1. Return a generic `401` for this rejection.** A generic response would give HTTP callers no reason code specific to `none` (R1).

## Consequences

**Negative**

- Clients that produce tokens with `none` need to use a signing algorithm the verifier accepts before those tokens can authenticate a request (R1).
````

### Message to the user

ADR-0013 records the verifier rejection and the HTTP response as one rule. Coverage is still missing. A request-level test that exercises the verifier can confirm both status `401` and reason code `TOKEN_ALG_NONE`.

What date did the security architect approve ADR-0013?
