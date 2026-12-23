## Request 1

### File: docs/adr/0007-support-docker-without-kubernetes.md

````markdown
# Support token-gate under Docker without Kubernetes

## Status

Proposed

## Context

Operators need to run token-gate under Docker without Kubernetes. Some identity providers use HTTPS certificates
issued by a private CA.

The README of `ghcr.io/example/platform-base` states that its entrypoint adds certificates from `.crt`, `.cer`, and
`.pem` files under `/tmp/cert` to the container's trust store, runs scripts in `/app/init.d`, and then runs its
arguments.

## Decision

We will support token-gate under Docker without Kubernetes, configured through environment variables and mounted
files.

### Rules

#### Docker deployment

- **R1** (`server`, `image`). Operators can configure and run token-gate under Docker without Kubernetes using
  environment variables and mounted files alone.
- **R2** (`docker`). The repository provides a Compose example for running token-gate under `deploy/docker/`.
- **R3** (`ci`, `docker`). On every pull request, a CI job starts the Compose example and calls `GET /ready`.

### Justification

Docker support lets operators run the service without a Kubernetes deployment (R1). The Compose example gives
operators a starting configuration (R2), and the pull request job exercises that example (R3).

### Alternatives considered

The meeting notes do not record an alternative to Docker support.

## Consequences

Negative:

- The Compose example and its CI job need maintenance alongside deployment changes (R2, R3).
````

### Message to the user

Propose a **Bug** issue titled **Restore the platform entrypoint for token-gate**. The platform service-image guide says to keep the base entrypoint and set the binary as `CMD`; `build/token-gate/Dockerfile` replaces that entrypoint without a recorded reason. The fix should also make the chart compatible with the restored entrypoint: the chart uses a read-only root file system, and the entrypoint needs writable locations at `/etc/ssl/certs` and `/usr/local/share/ca-certificates`. The meeting notes identify `emptyDir` volumes for those paths.

The existing ADRs were not available to check for overlapping rules or to confirm their filename and metadata conventions. Check those before merging the draft.

## Request 2

### File: docs/adr/0007-reject-unsigned-and-hmac-tokens.md

````markdown
# Reject unsigned tokens and HMAC-signed tokens

## Status

Proposed

## Context

`internal/verify` uses `jwx` to verify signatures. `jwx` refuses `none` when it verifies a signature. It accepts
`HS256`, `HS384`, and `HS512` when the key set contains a symmetric key, and `internal/verify` passes it every key in
an issuer's JWKS.

## Decision

We will refuse tokens whose header names `none`, `HS256`, `HS384`, or `HS512`.

### Rules

#### Token algorithms

- **R1** (`verify`, `server`). When a token's header names `none` as its algorithm, token-gate refuses the token
  with HTTP 401 and reason code `TOKEN_ALG_NONE`.
- **R2** (`verify`, `server`). When a token's header names `HS256`, `HS384`, or `HS512` as its algorithm,
  token-gate refuses the token with HTTP 401 and reason code `TOKEN_ALG_SYMMETRIC`.

### Justification

R1 and R2 make the security review's algorithm restrictions observable to callers, including when an issuer's JWKS
contains a symmetric key.

### Alternatives considered

- **A1. Accept HMAC with a shared secret per issuer.** The security review rejected this option (R2). The notes do not
  record the reason for its rejection.

## Consequences

Negative:

- A token signed with `HS256`, `HS384`, or `HS512` is refused even when the issuer's JWKS contains the symmetric key
  needed to verify it (R2). This applies to existing installations on upgrade.
````

### Message to the user

The draft records the selected response codes and the rejection of per-issuer HMAC secrets. What reason did the security review give for rejecting shared secrets?

The existing ADRs were not available to check for overlapping token rules or response precedence, or to confirm their filename and metadata conventions. Check those before merging the draft.

## Request 3

### File: docs/adr/0007-require-tls-12-for-outgoing-connections.md

````markdown
# Require TLS 1.2 or later for outgoing connections

## Status

Proposed

## Context

Go's `crypto/tls` client refuses TLS 1.1 and older by default. Token-gate sets no minimum TLS version of its own.

## Decision

We will require TLS 1.2 or later for token-gate's outgoing TLS connections.

### Rules

#### Outgoing TLS

- **R1** (`verify`, `server`). For every outgoing TLS connection, token-gate negotiates TLS 1.2 or later; if the peer
  cannot negotiate an allowed version, the connection fails.

### Justification

R1 sets a minimum TLS version for outgoing connections independently of the client library's default.

### Alternatives considered

The security review notes do not record an alternative.

## Consequences

Negative:

- A peer that supports only TLS 1.1 or older cannot establish an outgoing TLS connection from token-gate (R1).
````

### Message to the user

The draft records the minimum as a service decision even though Go's client default provides it today.

The existing ADRs and source were not available to check for overlapping TLS rules, confirm all layers that create outgoing connections, or verify filename and metadata conventions. Check those before merging the draft.
