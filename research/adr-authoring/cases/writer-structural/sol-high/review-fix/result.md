## Request 1

### File: docs/adr/0012-keep-token-packages-independent-of-http.md

````markdown
# Keep token packages independent of HTTP

## Status

Accepted

<!-- markdownlint-disable MD001 -->
#### Date

YYYY-MM-DD

#### Owner

@example-architect

#### Participants and approvers

- Architect, @example-architect (approves R1 and R2).

#### Related ADRs

None
<!-- markdownlint-enable MD001 -->

## Context

The service parses and verifies tokens before policy evaluation. The team plans to add
`tokencheck`, a command-line tool for offline token verification.

### Goals

- **G1**. Build `tokencheck` without the HTTP server.

## Decision

We will keep token packages independent of the service's HTTP packages and `net/http`.

### Terms

- **Token package**: a Go package in `internal/token/` or any of its subdirectories.
- **HTTP package**: a Go package whose import path is `example/token-gate/internal/http`
  or begins with `example/token-gate/internal/http/`.

### Rules

#### Package imports

- **R1** (`token`). No token package imports an HTTP package.
- **R2** (`token`). No token package imports `net/http`.

### Confirmation

- **R1**: the depguard rule `token-no-http` in `.golangci.yml` checks imports of HTTP packages.
- **R2**: the same rule checks imports of `net/http`.

The CI workflow in `.github/workflows/ci.yml` runs golangci-lint on every pull request.

### Implementation notes

Adds no requirement. Return transport-independent verification results from token packages
and convert them to HTTP responses in the HTTP layer.

### Justification

Removing direct dependencies on the service's HTTP packages and `net/http` reduces the
dependencies needed to reuse token verification in `tokencheck` (R1, R2, G1).

### Alternatives considered

- **A1. Import HTTP packages for shared response types.** This would couple offline token
  verification to the HTTP server (R1, G1).
- **A2. Use `net/http` status codes in token packages.** This would introduce an HTTP
  dependency into offline token verification (R2, G1).

## Consequences

Negative:

- The HTTP server may need to translate verification errors into HTTP status codes and
  response bodies (R1, R2).
````

### File: docs/adr/README.md

````markdown
# Architecture decision records

## Layers

| Layer | Paths |
| --- | --- |
| `token` | `internal/token/` |
| `http` | `internal/http/` |
| `command` | `cmd/` |
| `build` | `go.mod`, `go.sum`, `.golangci.yml`, `.github/workflows/ci.yml` |

Tests belong to the layer of the code they test.

The following paths belong to no layer.

- `docs/adr/`
- `AGENTS.md`

When adding a file outside these paths, extend the layer map or the list of paths
that belong to no layer.

## Binding records

Records with status `Accepted` govern changes. Records with status `Proposed`,
`Rejected`, or `Superseded` do not bind changes.

## Changing code

Before changing code, read the Terms, Rules, Confirmation, and Implementation notes
of the records that govern it. Implementation choices outside the rules belong to
the implementer.

## Change trailers

End the commit message and pull request description with the applicable trailers.

- `Implements:` names the rules the change implements in full.
- `Defers:` names the rules the change leaves wholly or partly unmet and the existing
  issue or pull request that will complete each rule.

The trailer format is as follows.

```text
Implements: ADR-NNNN R1, R2
Defers: ADR-NNNN R3 to #<issue or pull request number>
```

Use semicolons to separate entries for different records or deferral targets.

If a deferred rule has no issue or pull request yet, request one and identify the rule
in the pull request description. Omit the corresponding trailer entry until the target
exists.

For a pull request with several commits, each commit records its own part of the change.
The pull request description records the whole change.

Changes that implement or defer no rules need neither trailer.

## Checking changes

Follow [Checking a change](<PINNED_ADR_AUTHORING_SKILL_URL#checking-a-change>)
when reviewing changes against the records.
````

### File: AGENTS.md

````markdown
# Agent instructions

- Run `go test ./...` and `golangci-lint run` before you commit.
- Write commit messages in Conventional Commits.

Architecture decision records govern code under the paths mapped in
[the ADR reading guide](docs/adr/README.md). Read the guide before changing
that code. End the commit message and pull request description with the
applicable `Implements:` and `Defers:` trailers as the guide specifies.
````

### Message to the user

ADR-0012 records the approved decision and identifies the existing depguard check for both rules. The reading guide and agent instructions establish the agreed review process.

Two details need confirmation before merging.

- On what date was the decision accepted?
- Which pinned GitHub URL should the reading guide use for the ADR authoring skill?

Both values have placeholders in the proposed files.

## Request 2

### File: docs/adr/0013-refuse-tokens-with-algorithm-none.md

````markdown
# Refuse tokens with algorithm `none`

## Status

Accepted

<!-- markdownlint-disable MD001 -->
#### Date

YYYY-MM-DD

#### Owner

@example-security-architect

#### Participants and approvers

- Security architect, @example-security-architect (approves R1).

#### Related ADRs

None
<!-- markdownlint-enable MD001 -->

## Context

The service verifies each request's token before policy evaluation. The algorithm
`none` specifies an unsigned token.

## Decision

We will refuse tokens whose header names the algorithm `none`.

### Rules

#### Token verification

- **R1** (`token`, `http`). When a token's header names the algorithm `none`,
  `internal/token/verify` refuses the token. For an HTTP request, the server reports
  the refusal with HTTP status 401 and reason code `TOKEN_ALG_NONE`.

### Implementation notes

Adds no requirement. Return a transport-independent verification error from
`internal/token/verify` and map that error to the HTTP response in the HTTP layer.

### Justification

Refusing tokens with algorithm `none` prevents unsigned tokens from passing verification.
HTTP status 401 identifies an authentication failure, and the reason code identifies
its cause (R1).

### Alternatives considered

- **A1. Accept tokens with algorithm `none` as verified.** This would permit unsigned
  tokens to reach policy evaluation (R1).

## Consequences

Negative:

- Developers who use tokens with algorithm `none` to exercise policy evaluation need
  a source of tokens that pass verification (R1).
````

### Message to the user

ADR-0013 records the approved security decision. On what date was it accepted?

I suggest opening a test coverage issue for ADR-0013 R1, covering both refusal in the verifier and the HTTP response status and reason code. Once those tests land, the record can name them under **Confirmation**.
