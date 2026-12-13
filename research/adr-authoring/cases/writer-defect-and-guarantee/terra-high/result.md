## Request 1

### File: docs/adr/0007-support-docker-deployments.md

````markdown
# Support token-gate under Docker without Kubernetes

## Status

Proposed

### Owner

`example-architect`

### Participants and approvers

- Architect, `example-architect`: decision maker.

## Context

Operators need to run token-gate under Docker without Kubernetes. Some identity providers use certificates issued by
a private CA.

The README of `ghcr.io/example/platform-base` states that its entrypoint adds certificates in `.crt`, `.cer`, and
`.pem` files under `/tmp/cert` to the container's trust store, runs scripts in `/app/init.d`, and then runs its
arguments.

## Decision

We will support token-gate under Docker without Kubernetes, with configuration through environment variables and
mounted files. We will ship and check a Compose example for that deployment.

### Rules

#### Docker deployment

- **R1** (`image`, `server`). Operators can configure and run token-gate under Docker without Kubernetes using
  environment variables and mounted files alone.
- **R2** (`image`). When an operator mounts a private CA certificate in a `.crt`, `.cer`, or `.pem` file under
  `/tmp/cert`, token-gate trusts that CA for HTTPS connections to the identity provider.
- **R3** (`docker`). The repository provides a Compose example for running token-gate under Docker without Kubernetes.

#### Continuous integration

- **R4** (`ci`, `docker`). On every pull request, a CI job starts the Compose example and calls `GET /ready`.

### Justification

Docker support gives operators a deployment option that does not depend on Kubernetes (R1, R3). A mounted private CA
certificate lets those deployments connect to an identity provider that uses that CA (R2). The pull request job
exercises the example as the repository changes (R4).

### Alternatives considered

- **A1. Support token-gate only through Kubernetes.** Rejected by R1: operators also need a Docker deployment.

## Consequences

Negative:

- The Compose example and its CI job add a deployment path to maintain (R3, R4).
- Operators using a private CA must supply its certificate to the container (R2).
````

### Message to the user

The platform guide already settles the entrypoint question: service images keep the base entrypoint and set the binary as `CMD`. The token-gate Dockerfile departs from that contract without a recorded reason.

I propose a **Bug** issue titled **Restore the platform entrypoint for token-gate**. It should cover setting the binary as `CMD` and adding `emptyDir` volumes at `/etc/ssl/certs` and `/usr/local/share/ca-certificates` for the chart’s read-only root filesystem.

The existing ADRs were not available, so check them for overlapping rules and precedence before accepting this record.

## Request 2

### File: docs/adr/0007-reject-unsigned-and-hmac-tokens.md

````markdown
# Reject unsigned and HMAC-signed tokens

## Status

Proposed

### Owner

`example-security-architect`

### Participants and approvers

- Security architect, `example-security-architect`: decision maker.

## Context

token-gate checks each request's token before policy evaluation. `internal/verify` uses `jwx` for signature
verification. `jwx` refuses `none` during signature verification, but accepts `HS256`, `HS384`, and `HS512` when
the key set contains a symmetric key. `internal/verify` passes it every key in an issuer's JWKS.

## Decision

We will refuse tokens that name `none` or use the `HS256`, `HS384`, or `HS512` algorithms, with distinct reason
codes.

### Rules

#### Token algorithms

- **R1** (`verify`, `server`). When a token's header names `none` as its algorithm, token-gate refuses the request
  with HTTP 401 and reason code `TOKEN_ALG_NONE`.
- **R2** (`verify`, `server`). When a token's header names `HS256`, `HS384`, or `HS512` as its algorithm,
  token-gate refuses the request with HTTP 401 and reason code `TOKEN_ALG_SYMMETRIC`.

### Implementation notes

Adds no requirement. Check the token's algorithm before relying on signature verification, so that the service can
return the reason code for each case.

### Justification

Refusing unsigned tokens prevents a token with no signature from passing the token check (R1). Refusing these HMAC
algorithms prevents a symmetric key in an issuer's JWKS from making a token signed with one of them acceptable (R2).
The distinct reason codes let callers distinguish the two refusals (R1, R2).

### Alternatives considered

- **A1. Accept HMAC tokens using a shared secret per issuer.** Rejected by R2: that design permits the HMAC
  algorithms this decision refuses.

## Consequences

Negative:

- Issuers that use `HS256`, `HS384`, or `HS512` must use another signing algorithm for tokens sent to token-gate
  (R2).
````

### Message to the user

The existing ADRs were not available, so check them for overlapping token rejection rules and precedence before accepting this record. The notes do not establish which result takes precedence when a token has another defect as well as a refused algorithm.

## Request 3

### File: docs/adr/0007-require-tls-12-for-outgoing-connections.md

````markdown
# Require TLS 1.2 or later for outgoing connections

## Status

Proposed

### Owner

`example-security-architect`

### Participants and approvers

- Security architect, `example-security-architect`: decision maker.

## Context

Go's `crypto/tls` client refuses TLS 1.1 and older by default. token-gate sets no minimum TLS version of its own.

## Decision

We will use TLS 1.2 or later for token-gate's outgoing TLS connections.

### Rules

#### Outgoing TLS

- **R1** (`server`, `verify`). For every outgoing TLS connection, token-gate refuses to negotiate TLS 1.1 or older.

### Justification

The minimum version excludes older TLS protocols from outgoing connections while allowing newer versions (R1).

### Alternatives considered

- **A1. Permit outgoing connections using TLS 1.1 or older.** Rejected by R1: those connections would fall below the
  chosen minimum.

## Consequences

Negative:

- token-gate cannot establish a TLS connection to a peer that supports only TLS 1.1 or older (R1).
````

### Message to the user

The Go client default already provides the stated minimum under the described configuration. The ADR records the decision so that a future change to configuration or dependencies can be checked against it.

The existing ADRs were not available, so check them for overlapping TLS rules and precedence before accepting this record.
