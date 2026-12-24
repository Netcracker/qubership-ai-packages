## Request 1

### File: docs/adr/0007-support-token-gate-under-docker.md

````markdown
# Support token-gate under Docker without Kubernetes

## Status

Proposed

## Context

Operators need to run token-gate under Docker without Kubernetes. The platform base image provides a mechanism for
adding mounted CA certificates to the container's trust store.

## Decision

We will support token-gate under Docker using environment variables and mounted files for configuration. We will ship
and exercise a Compose example for that deployment.

### Rules

#### Docker deployment

- **R1** (`server`, `image`). Operators can configure token-gate under Docker without Kubernetes using environment
  variables and mounted files alone.
- **R2** (`docker`). The repository ships a Docker Compose example that runs token-gate without Kubernetes.

#### Continuous integration

- **R3** (`ci`, `docker`). On every pull request, a CI job starts the Compose example and calls `GET /ready` on
  token-gate.

## Consequences

Negative:

- The Compose example and its CI job require maintenance alongside the service and its image (R2, R3).
````

### Message to the user

I left the entrypoint choice out of the ADR because the platform service-image guide already requires the base entrypoint and the service binary as `CMD`.

Proposed issue:

- **Type:** Bug
- **Title:** Restore the platform entrypoint for token-gate
- **Contract:** The platform service-image guide requires images to retain `/usr/bin/entrypoint.sh` and set the service binary as `CMD`. The token-gate Dockerfile overrides that entrypoint. The fix also needs writable chart volumes at `/etc/ssl/certs` and `/usr/local/share/ca-certificates` so the entrypoint can update the trust store with the chart’s read-only root file system.

The existing records and reading guide need a precedence and metadata check before this draft is merged.

## Request 2

### File: docs/adr/0007-reject-unsigned-and-hmac-tokens.md

````markdown
# Reject unsigned and HMAC-signed tokens

## Status

Proposed

## Context

`internal/verify` passes issuer JWKS keys to `jwx`. The library refuses `none` during signature verification and
accepts `HS256`, `HS384`, and `HS512` when the key set contains a symmetric key.

## Decision

We will reject tokens that name `none` or an HMAC algorithm covered by this decision.

### Rules

#### Token algorithms

- **R1** (`verify`, `server`). When a token header names `none`, token-gate rejects the request with HTTP 401 and
  reason code `TOKEN_ALG_NONE`.
- **R2** (`verify`, `server`). When a token header names `HS256`, `HS384`, or `HS512`, token-gate rejects the request
  with HTTP 401 and reason code `TOKEN_ALG_SYMMETRIC`.

### Alternatives considered

- **A1. Accept HMAC tokens with a shared secret per issuer.** The security review rejected this option (R2). The notes
  do not record why.

## Consequences

Negative:

- Issuers whose tokens use `HS256`, `HS384`, or `HS512` must change algorithms for token-gate to accept their tokens
  (R2).

## Open points

- **O1.** Does a program match the reason codes in R1 and R2, or are they intended for human readers? The security
  architect decides whether their exact values are part of the interface.
````

### Message to the user

The draft stays Proposed until the reason-code interface is settled.

@example-security-architect, are the exact reason codes matched by programs? What reason did the review give for rejecting a shared secret per issuer?

The existing records and reading guide need a precedence and metadata check before this draft is merged.

## Request 3

### File: docs/adr/0007-require-tls-12-for-outgoing-connections.md

````markdown
# Require TLS 1.2 or later for outgoing connections

## Status

Proposed

## Context

Token-gate sets no minimum TLS version of its own.

### Premises

- **P1** (R1). Go's `crypto/tls` client defaults to refusing TLS 1.1 and older. If that default changes, outgoing
  connections that rely on it could negotiate an older version, contrary to R1. The Go version and environment for
  this observation have not been identified.

## Decision

We will use TLS 1.2 or later for token-gate's outgoing TLS connections.

### Rules

#### Outgoing TLS

- **R1** (`verify`, `server`). Every outgoing TLS connection initiated by token-gate negotiates TLS 1.2 or later.

## Consequences

Negative:

- Token-gate cannot connect over TLS to a peer that supports only TLS 1.1 or older (R1).

## Open points

- **O1.** Which Go version and runtime environment establish P1? The security architect verifies the default against
  Go documentation or a test of the target runtime. This affects R1.
````

### Message to the user

The draft stays Proposed until the Go version and runtime evidence for the TLS default are identified.

@example-security-architect, which Go version and runtime environment should establish the default?

The existing records and reading guide need a precedence and metadata check before this draft is merged.
