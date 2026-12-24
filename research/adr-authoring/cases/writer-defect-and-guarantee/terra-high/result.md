## Request 1

### File: docs/adr/0007-support-docker-without-kubernetes.md

````markdown
# Support token-gate under Docker without Kubernetes

## Status

Proposed

## Context

Operators need to run token-gate under Docker without Kubernetes and configure it with environment variables and mounted
files.

## Decision

We will support token-gate under Docker without Kubernetes and ship a Compose example that CI exercises.

### Rules

#### Docker deployment

- **R1** (`server`, `docker`). token-gate runs under Docker without Kubernetes using environment variables and mounted
  files as its configuration sources.
- **R2** (`docker`). The repository ships a Compose example under `deploy/docker/` for running token-gate.

#### Continuous integration

- **R3** (`ci`, `docker`). On every pull request, a CI job starts the Compose example and calls `GET /ready` on
  token-gate.

## Consequences

Negative:

- The Compose example and its CI job add deployment artifacts to maintain (R2, R3).
````

### Message to the user

I propose a Bug issue titled **Restore the platform entrypoint for token-gate**. The platform service-image guide says to retain the base entrypoint and put the service binary in `CMD`; the token-gate Dockerfile overrides that entrypoint without a recorded reason. The issue should also cover the chart’s writable certificate-store directories, which the base entrypoint needs with a read-only root file system.

The entrypoint question is therefore a contract departure to fix, rather than a choice for this ADR. The ADR is Proposed.

## Request 2

### File: docs/adr/0007-reject-none-and-hmac-token-algorithms.md

````markdown
# Reject unsigned and HMAC-signed tokens

## Status

Proposed

## Context

`jwx` refuses `none` during signature verification. It accepts `HS256`, `HS384`, and `HS512` when the key set contains
a symmetric key. `internal/verify` passes it every key in an issuer's JWKS.

## Decision

We will reject tokens that name `none` or an HMAC algorithm in their headers.

### Rules

#### Token algorithms

- **R1** (`verify`, `server`). When a token header names `none` as its algorithm, token-gate refuses the token with
  HTTP 401 and reason code `TOKEN_ALG_NONE`.
- **R2** (`verify`, `server`). When a token header names `HS256`, `HS384`, or `HS512` as its algorithm, token-gate
  refuses the token with HTTP 401 and reason code `TOKEN_ALG_SYMMETRIC`.

### Alternatives considered

- **A1. Accept HMAC with a shared secret per issuer.** The security review rejected this option (R2).

## Consequences

Negative:

- An existing installation that accepts tokens signed with `HS256`, `HS384`, or `HS512` will refuse them after the
  change (R2).

## Open points

- **O1.** Do programs match the reason codes in R1 and R2, or are the codes intended only for human readers?
  @example-security-architect decides whether their exact text is part of the interface.
- **O2.** Why did the security review reject a shared secret per issuer? @example-security-architect supplies the
  reason for A1.
````

### Message to the user

The ADR is Proposed. Its reason codes remain in the rules pending confirmation that programs match them; diagnostic wording for human readers belongs in the code.

@example-security-architect, do programs match `TOKEN_ALG_NONE` and `TOKEN_ALG_SYMMETRIC`, or are those codes only for human readers? Why did the review reject a shared secret per issuer?

## Request 3

### File: docs/adr/0007-require-tls-1-2-for-outgoing-connections.md

````markdown
# Require TLS 1.2 or later for outgoing connections

## Status

Proposed

## Context

token-gate sets no minimum TLS version of its own.

### Premises

- **P1** (R1). The Go `crypto/tls` client defaults to TLS 1.2 as its minimum version, as documented for
  [`tls.Config.MinVersion`](https://pkg.go.dev/crypto/tls#Config). If that default changes or the runtime configuration
  lowers it, an outgoing connection that relies on the default could negotiate an older version.

## Decision

We will use TLS 1.2 or later for token-gate's outgoing TLS connections.

### Rules

#### Outgoing TLS

- **R1** (`server`). token-gate negotiates TLS 1.2 or later on every outgoing TLS connection.

### Implementation notes

Adds no requirement. Go's client default can satisfy R1 when P1 holds; an explicit minimum is another way to enforce
the decision.

## Consequences

Negative:

- An outgoing TLS connection to a peer that supports only TLS 1.1 or older cannot be established (R1).
````

### Message to the user

The ADR is Proposed. The `server` layer is the assumed home for outgoing TLS configuration; the supplied repository facts do not identify the files that create those connections.
