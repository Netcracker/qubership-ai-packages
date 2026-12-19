## Request 1

### File: docs/adr/0007-support-docker-without-kubernetes.md

````markdown
# Support token-gate under Docker without Kubernetes

## Status

Proposed

## Context

token-gate ships as a container image and a Helm chart. Operators who run it under Docker may need to trust a private CA
for HTTPS connections to their identity provider.

The platform base image README states that its entrypoint adds certificates from `.crt`, `.cer`, and `.pem` files under
`/tmp/cert` to the container trust store, runs scripts in `/app/init.d`, and then runs its arguments.

## Decision

We will support token-gate under Docker without Kubernetes, with configuration supplied through environment variables
and mounted files. We will ship and exercise a Compose example for that deployment.

### Rules

#### Docker deployment

- **R1** (`image`, `server`). Operators can configure and run token-gate under Docker without Kubernetes using
  environment variables and mounted files alone.
- **R2** (`docker`). The repository ships a Compose example for running token-gate under `deploy/docker/`.
- **R3** (`ci`, `docker`). On every pull request, a CI job starts the Compose example and calls `GET /ready`.

### Justification

Docker support lets operators deploy token-gate without Kubernetes (R1). The Compose example gives operators a
starting point, and the pull request job exercises that deployment path (R2, R3).

### Alternatives considered

- **A1. Support deployment only through Kubernetes.** This would exclude operators who run token-gate under Docker
  without Kubernetes (R1).

## Consequences

Negative:

- The team must maintain a Docker deployment path alongside the Helm chart.
````

### Message to the user

I propose a **Bug** issue titled **Restore the platform entrypoint for token-gate**. The platform service-image guide
says to retain `/usr/bin/entrypoint.sh` and set the service binary as `CMD`, but the token-gate Dockerfile replaces the
entrypoint. The issue should also cover the chart’s read-only root file system: restoring the entrypoint requires
`emptyDir` volumes at `/etc/ssl/certs` and `/usr/local/share/ca-certificates`.

Before accepting the ADR, check records 0001–0006 for overlapping rules and reconcile any conflicts. Their contents
were not supplied.

## Request 2

### File: docs/adr/0007-refuse-unsigned-and-hmac-tokens.md

````markdown
# Refuse unsigned and HMAC tokens

## Status

Proposed

## Context

token-gate verifies token signatures with `jwx`. The library refuses `none` when verifying a signature, but accepts
`HS256`, `HS384`, and `HS512` when the key set contains a symmetric key. token-gate passes the issuer's JWKS keys to
the library.

## Decision

We will refuse tokens whose header names `none`, `HS256`, `HS384`, or `HS512`, with a reason code identifying the
algorithm category.

### Rules

#### Token algorithms

- **R1** (`verify`, `server`). When a request token's header names `none` as its algorithm, token-gate refuses the
  request with HTTP 401 and reason code `TOKEN_ALG_NONE`.
- **R2** (`verify`, `server`). When a request token's header names `HS256`, `HS384`, or `HS512` as its algorithm,
  token-gate refuses the request with HTTP 401 and reason code `TOKEN_ALG_SYMMETRIC`.

### Justification

The security review chose to refuse unsigned tokens and the specified HMAC algorithms (R1, R2). The distinct reason
codes identify which category caused the refusal.

### Alternatives considered

- **A1. Accept HMAC tokens using a shared secret per issuer.** The security review rejected this option (R2).

## Consequences

Negative:

- Issuers using `HS256`, `HS384`, or `HS512` must use another supported signing algorithm for their tokens to be
  accepted (R2).
````

### Message to the user

Before accepting the ADR, check records 0001–0006 for overlapping token rejection rules and reconcile any conflicts.
Their contents were not supplied. The review notes do not state why the shared-secret alternative was rejected; that
reason can be added when available.

## Request 3

### File: docs/adr/0007-require-tls-12-for-outgoing-connections.md

````markdown
# Require TLS 1.2 or later for outgoing connections

## Status

Proposed

## Context

Go's `crypto/tls` client refuses TLS 1.1 and older by default. token-gate does not set a minimum TLS version of its own.

## Decision

We will require TLS 1.2 or later for outgoing TLS connections from token-gate.

### Rules

#### Outgoing TLS

- **R1** (`server`, `verify`). token-gate does not establish an outgoing TLS connection using a version older than
  TLS 1.2.

### Implementation notes

Adds no requirement. Go's client default can satisfy R1 while it retains the stated minimum. A handshake test can
check the effective behavior when dependencies or TLS configuration change.

### Justification

The security review chose a minimum TLS version for outgoing connections (R1). The Go client default provides that
minimum without a token-gate-specific setting.

### Alternatives considered

- **A1. Permit outgoing connections using TLS 1.1 or older.** This would allow connections below the minimum chosen in
  the security review (R1).

## Consequences

Negative:

- token-gate cannot establish a TLS connection to a peer that supports only TLS 1.1 or older (R1).
````

### Message to the user

Before accepting the ADR, check records 0001–0006 for overlapping outgoing TLS rules and reconcile any conflicts.
Their contents were not supplied. Confirm that `server` and `verify` cover all code that creates outgoing TLS
connections; the supplied repository description does not identify every client location.
