## Request 1

### File: docs/adr/0007-support-docker-without-kubernetes.md

````markdown
# Support token-gate under Docker without Kubernetes

## Status

Proposed

### Owner

`@example-architect`

### Participants and approvers

- Architect, `@example-architect`: decides the Docker support approach.

## Context

token-gate ships as a container image and a Helm chart. Operators using Docker need to configure the service without
Kubernetes.

The platform base image README describes its entrypoint, `/usr/bin/entrypoint.sh`. It adds certificates from `.crt`,
`.cer`, and `.pem` files under `/tmp/cert` to the container trust store, runs scripts in `/app/init.d`, and then runs its
arguments. Operators can use that certificate support for HTTPS connections to an identity provider with a private CA.

## Decision

We will support token-gate under Docker without Kubernetes, using environment variables and mounted files for
configuration. We will ship and exercise a Compose example.

### Rules

#### Docker support

- **R1** (`image`). Operators can configure and run token-gate under Docker without Kubernetes using environment
  variables and mounted files alone.
- **R2** (`docker`). The repository provides a Compose example under `deploy/docker/` that runs token-gate.
- **R3** (`ci`, `docker`). A CI job on every pull request starts the Compose example and calls `GET /ready` on
  token-gate.

### Justification

Environment variables and mounted files let operators configure token-gate without Kubernetes resources (R1).
The Compose example gives operators a starting point and gives CI a deployment to exercise (R2, R3).

### Alternatives considered

- **A1. Support deployment only through the Helm chart.** Rejected by R1: Docker operators need a deployment path that
  does not depend on Kubernetes.

## Consequences

Negative:

- The Docker deployment path and its Compose example need maintenance alongside the Helm chart.
````

### Message to the user

The record is proposed. Please confirm the approvers and check ADRs 0001–0006 for overlapping rules before acceptance; their contents were not supplied.

I propose a **Bug** issue titled “Restore the platform entrypoint for token-gate.” The platform service-image guide requires the base entrypoint with the binary as `CMD`, but the token-gate Dockerfile replaces it without a recorded reason. The fix also needs writable `emptyDir` mounts at `/etc/ssl/certs` and `/usr/local/share/ca-certificates` for the chart’s read-only root file system.

## Request 2

### File: docs/adr/0007-refuse-unsigned-and-hmac-tokens.md

````markdown
# Refuse unsigned and HMAC tokens

## Status

Proposed

### Owner

`@example-security-architect`

### Participants and approvers

- Security architect, `@example-security-architect`: decides the token algorithm restrictions.

## Context

token-gate checks each request's token before policy evaluation. It uses `jwx` to verify signatures and passes the
issuer's JWKS keys to the library. `jwx` refuses `none` during signature verification and accepts `HS256`, `HS384`,
and `HS512` when the key set contains a symmetric key.

## Decision

We will refuse tokens whose header names `none` or an HMAC algorithm covered by this decision, with a distinct reason
code for each case.

### Rules

#### Token algorithms

- **R1** (`verify`, `server`). When a request's token header names `none` as its algorithm, token-gate refuses the
  request with HTTP 401 and reason code `TOKEN_ALG_NONE`.
- **R2** (`verify`, `server`). When a request's token header names `HS256`, `HS384`, or `HS512` as its algorithm,
  token-gate refuses the request with HTTP 401 and reason code `TOKEN_ALG_SYMMETRIC`.

### Justification

The restrictions exclude unsigned tokens and the specified shared-secret signature algorithms from token-gate's
accepted tokens (R1, R2). The reason codes distinguish the two refusals for callers (R1, R2).

### Alternatives considered

- **A1. Accept HMAC tokens with a shared secret per issuer.** Rejected by R2: tokens naming the specified HMAC
  algorithms are refused even when an issuer has a symmetric key.

## Consequences

Negative:

- Issuers using `HS256`, `HS384`, or `HS512` must use another signature algorithm for tokens sent to token-gate (R2).
````

### Message to the user

The record is proposed. Please confirm the approvers and check ADRs 0001–0006 for overlapping token rejection rules before acceptance; their contents were not supplied. The existing `jwx` refusal of `none` does not establish that token-gate returns the specified reason code.

## Request 3

### File: docs/adr/0007-require-tls-12-for-outgoing-connections.md

````markdown
# Require TLS 1.2 or later for outgoing connections

## Status

Proposed

### Owner

`@example-security-architect`

### Participants and approvers

- Security architect, `@example-security-architect`: decides the minimum outgoing TLS version.

## Context

token-gate is a Go service. Go's `crypto/tls` client refuses TLS 1.1 and older by default, and token-gate sets no
minimum TLS version of its own.

## Decision

We will require TLS 1.2 or later for token-gate's outgoing TLS connections.

### Rules

#### Outgoing TLS

- **R1** (`verify`, `server`). When token-gate establishes an outgoing TLS connection, it refuses to negotiate a
  version older than TLS 1.2.

### Justification

The minimum excludes older TLS versions from outgoing connections (R1).

### Alternatives considered

- **A1. Allow outgoing connections to negotiate TLS 1.1 or older.** Rejected by R1: those connections would use a
  version below the chosen minimum.

## Consequences

Negative:

- token-gate cannot establish a TLS connection to a peer that supports only TLS 1.1 or older (R1).
````

### Message to the user

The record is proposed. Please confirm the approvers and check ADRs 0001–0006 for overlapping TLS rules before acceptance; their contents were not supplied. Go’s default provides the stated minimum, but the supplied facts do not establish a test that confirms it for every outgoing connection.
