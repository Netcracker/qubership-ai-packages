## Request 1

### File: docs/adr/0007-support-docker-deployments.md

````markdown
# Support token-gate under Docker without Kubernetes

## Status

Proposed

### Owner

@example-architect

### Participants and approvers

- Architect, @example-architect: decides the Docker deployment approach.

## Context

Token-gate ships as a container image and a Helm chart. Operators running it under Docker need to trust a private CA for
HTTPS calls to the identity provider.

The platform base image README states that its entrypoint adds certificates in `.crt`, `.cer`, and `.pem` files under
`/tmp/cert` to the container trust store. It also runs scripts in `/app/init.d` before running its arguments.

## Decision

We will support token-gate under Docker without Kubernetes, configured through environment variables and mounted files.

### Rules

#### Docker deployment

- **R1** (`image`). Token-gate can be configured and run under Docker without Kubernetes, using environment variables
  and mounted files alone.
- **R2** (`docker`). The repository includes a Compose example under `deploy/docker/` that runs token-gate.

#### Continuous integration

- **R3** (`ci`, `docker`). On every pull request, a CI job starts the Compose example and calls `GET /ready` on
  token-gate.

### Justification

Environment variables and mounted files let operators configure Docker deployments without Kubernetes (R1). The
Compose example and CI job provide a reproducible deployment and exercise its startup on pull requests (R2, R3).

## Consequences

Negative:

- The Compose example and its CI job need maintenance as deployment configuration changes.
````

### Message to the user

The Dockerfile overrides the platform entrypoint, although the platform service-image guide says to retain it and put
the service binary in `CMD`. I propose a **Bug** issue titled “Restore the platform entrypoint for token-gate.” It
should cover using the base entrypoint with `token-gate` as `CMD` and adding writable `emptyDir` volumes at
`/etc/ssl/certs` and `/usr/local/share/ca-certificates` for the chart’s read-only root file system.

The ADR is proposed. The existing records were not available to check for overlapping rules or to confirm their exact
metadata conventions; review those before merging.

## Request 2

### File: docs/adr/0007-reject-unsigned-and-hmac-tokens.md

````markdown
# Reject unsigned tokens and tokens signed with HMAC

## Status

Proposed

### Owner

@example-security-architect

### Participants and approvers

- Security architect, @example-security-architect: decides the token algorithm restrictions.

## Context

Token-gate checks each request's token before policy evaluation. Its signature verifier uses `jwx`, which refuses
`none` when verifying a signature. The library accepts `HS256`, `HS384`, and `HS512` when the key set contains a
symmetric key. The verifier passes it every key in an issuer's JWKS.

## Decision

We will reject tokens that name `none`, `HS256`, `HS384`, or `HS512` as their algorithm, with a reason code that
identifies the rejection.

### Rules

#### Token algorithms

- **R1** (`verify`, `server`). When a request's token header names `none` as its algorithm, token-gate refuses the
  token with HTTP 401 and reason code `TOKEN_ALG_NONE`.
- **R2** (`verify`, `server`). When a request's token header names `HS256`, `HS384`, or `HS512` as its algorithm,
  token-gate refuses the token with HTTP 401 and reason code `TOKEN_ALG_SYMMETRIC`.

### Implementation notes

Adds no requirement. The verifier can inspect the token's algorithm before signature verification so that the server
can return the reason codes in R1 and R2.

### Justification

Rejecting `none` prevents an unsigned token from proceeding as a verified token (R1). Rejecting the named HMAC
algorithms prevents a symmetric key in an issuer's JWKS from being used to accept a token signed with those algorithms
(R2).

### Alternatives considered

- **A1. Accept HMAC tokens using a shared secret for each issuer.** Rejected by R2: this would allow the HMAC
  algorithms that the security review excludes.

## Consequences

Negative:

- Issuers using `HS256`, `HS384`, or `HS512` must change their token signing configuration for token-gate to accept
  their tokens (R2).
````

### Message to the user

The ADR is proposed. The existing records were not available to check for conflicting token rules or to confirm their
exact metadata conventions; review those before merging.

## Request 3

### File: docs/adr/0007-require-tls-12-for-outgoing-connections.md

````markdown
# Require TLS 1.2 or later for outgoing connections

## Status

Proposed

### Owner

@example-security-architect

### Participants and approvers

- Security architect, @example-security-architect: decides the minimum outgoing TLS version.

## Context

Go's `crypto/tls` client refuses TLS 1.1 and older by default. Token-gate sets no minimum TLS version of its own.

## Decision

We will use TLS 1.2 or later for outgoing TLS connections.

### Rules

#### Outgoing TLS

- **R1** (`verify`, `server`). Every outgoing TLS connection made by token-gate negotiates TLS 1.2 or later.

### Implementation notes

Adds no requirement. Go's client default can satisfy R1 while it retains the stated minimum.

### Justification

The minimum excludes TLS 1.1 and older from outgoing connections (R1).

## Consequences

Negative:

- Token-gate cannot connect over TLS to a peer that supports only TLS 1.1 or older (R1).
````

### Message to the user

The ADR records the chosen minimum even though Go’s default already provides it. The existing records were not
available to check for conflicting TLS rules or to confirm their exact metadata conventions; review those before
merging.
