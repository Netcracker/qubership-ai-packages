## Request 1

### File: docs/adr/0007-support-docker-deployments.md

````markdown
# Support token-gate under Docker without Kubernetes

## Status

Proposed

### Owner

`@example-architect`

### Participants and approvers

- Architect, `@example-architect`: approves R1 to R3.

## Context

Some operators run token-gate without Kubernetes. They need to configure the service and connect it to an identity
provider over HTTPS, including when the provider uses a private CA.

The README of the platform base image states that its entrypoint adds certificates from `.crt`, `.cer`, and `.pem`
files under `/tmp/cert` to the container's trust store before it runs its arguments.

## Decision

We will support token-gate under Docker without Kubernetes, provide a Compose example, and exercise that example on
every pull request.

### Rules

#### Docker deployment

- **R1** (`image`, `server`). Operators can configure and run token-gate under Docker without Kubernetes using
  environment variables and mounted files alone.
- **R2** (`docker`). The repository provides a Compose example that runs token-gate without Kubernetes.

#### Pull request verification

- **R3** (`ci`). On every pull request, a CI job starts the Compose example and calls `GET /ready` on token-gate.

### Justification

Environment variables and mounted files let operators configure a deployment without Kubernetes (R1). The Compose
example gives operators a starting point (R2), and the pull request job exercises that example (R3).

### Alternatives considered

- **A1. Require Kubernetes to run token-gate.** Rejected by R1: operators also need a Docker deployment.

## Consequences

Negative:

- The Compose example and its CI job need maintenance as the service and its configuration change.
````

### Message to the user

I propose a **Bug** issue titled “Restore the platform entrypoint for token-gate.” The platform guide says service images keep the base entrypoint and set the binary as `CMD`; the token-gate Dockerfile overrides that entrypoint without a recorded reason. The fix also needs writable `emptyDir` volumes at `/etc/ssl/certs` and `/usr/local/share/ca-certificates` for the chart’s read-only root filesystem.

The existing ADRs were unavailable, so please check the proposed rules against records 0001–0006 and their metadata conventions before merging.

## Request 2

### File: docs/adr/0007-refuse-unsigned-and-hmac-tokens.md

````markdown
# Refuse unsigned and HMAC-signed tokens

## Status

Proposed

### Owner

`@example-security-architect`

### Participants and approvers

- Security architect, `@example-security-architect`: approves R1 and R2.

## Context

Token-gate checks request tokens before policy evaluation. Its `jwx` dependency refuses `none` when verifying a
signature. The dependency accepts `HS256`, `HS384`, and `HS512` when the key set contains a symmetric key, and
`internal/verify` passes it every key in an issuer's JWKS.

## Decision

We will refuse tokens that name `none`, `HS256`, `HS384`, or `HS512` as their signing algorithm.

### Rules

#### Token algorithms

- **R1** (`verify`, `server`). When a request token's header names `none` as its algorithm, token-gate responds with
  HTTP 401 and reason code `TOKEN_ALG_NONE`.
- **R2** (`verify`, `server`). When a request token's header names `HS256`, `HS384`, or `HS512` as its algorithm,
  token-gate responds with HTTP 401 and reason code `TOKEN_ALG_SYMMETRIC`.

### Justification

R1 excludes unsigned tokens. R2 excludes the listed HMAC algorithms even when an issuer's JWKS contains a symmetric
key.

### Alternatives considered

- **A1. Accept HMAC tokens using a shared secret per issuer.** Rejected by R2: token-gate would have to manage and
  trust a shared secret for each issuer.

## Consequences

Negative:

- Requests using tokens signed with `HS256`, `HS384`, or `HS512` receive HTTP 401 after this decision is implemented
  (R2).
````

### Message to the user

The existing ADRs were unavailable, so please check these rules against records 0001–0006 and their metadata conventions before merging. The `none` rejection supplied by `jwx` does not by itself establish the required HTTP status and reason code.

## Request 3

### File: docs/adr/0007-require-tls-12-for-outgoing-connections.md

````markdown
# Require TLS 1.2 or later for outgoing connections

## Status

Proposed

### Owner

`@example-security-architect`

### Participants and approvers

- Security architect, `@example-security-architect`: approves R1.

## Context

Go's `crypto/tls` client refuses TLS 1.1 and older by default. Token-gate sets no minimum TLS version of its own.

## Decision

We will use TLS 1.2 or later for token-gate's outgoing TLS connections.

### Rules

#### Outgoing TLS

- **R1** (`server`, `verify`). Token-gate does not establish an outgoing TLS connection using TLS 1.1 or an older
  version.

### Justification

The minimum version excludes older TLS protocols from outgoing connections (R1).

### Alternatives considered

- **A1. Permit outgoing connections using TLS 1.1 or older.** Rejected by R1: those connections would use an older TLS
  protocol.

## Consequences

Negative:

- Token-gate cannot establish a TLS connection to a peer that supports only TLS 1.1 or older (R1).
````

### Message to the user

The Go client default provides the stated minimum under the conditions in the notes, but the record preserves it as a service decision if the default or client configuration changes. The existing ADRs were unavailable, so please check R1 against records 0001–0006, confirm that `server` and `verify` cover all outgoing TLS clients, and check the metadata conventions before merging.
