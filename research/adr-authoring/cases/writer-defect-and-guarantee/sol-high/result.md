## Request 1

### File: docs/adr/0007-support-token-gate-under-docker.md

````markdown
# Support `token-gate` under Docker without Kubernetes

## Status

Proposed

## Context

The Helm chart deploys `token-gate` as a Kubernetes Pod. Operators who run the service under Docker need to make HTTPS
requests to an identity provider whose certificate a private CA issued.

### Goals

- **G1**. Let operators use the same procedure to trust a private CA for `token-gate` as for other platform images.

## Decision

We will support `token-gate` under Docker without Kubernetes and exercise the repository's Compose example on every
pull request.

### Rules

#### Docker deployment

- **R1** (`image`, `docker`). Operators can configure and run `token-gate` under Docker without Kubernetes using only
  environment variables and mounted files for service configuration.
- **R2** (`docker`). The repository includes a Compose example under `deploy/docker/` that starts `token-gate` without
  Kubernetes.

#### Pull request checks

- **R3** (`ci`). On every pull request, a CI job starts the Compose example under `deploy/docker/` and sends
  `GET /ready` to the `token-gate` instance it started.

### Implementation notes

Adds no requirement. For R2, show how to mount the private CA certificate under `/tmp/cert` for G1. For R3, use the
same Compose file that operators run so the job exercises the published example.

### Justification

A Compose example gives operators a starting point for configuring the service outside Kubernetes (R1, R2). Running
the example on every pull request can expose changes that break startup or make the readiness endpoint unreachable
(R3).
````

### Message to the user

I marked ADR-0007 `Proposed` pending team sign-off. I kept the entrypoint and Helm volume changes out of the ADR because the platform guide already requires service images to keep the base entrypoint and set the service binary as `CMD`.

I propose a **Bug** titled **Restore platform certificate installation for `token-gate`**. The Dockerfile overrides `/usr/bin/entrypoint.sh`, bypassing the platform’s installation of certificates from `/tmp/cert` and its execution of scripts in `/app/init.d`. Set `CMD ["token-gate"]` and let the image inherit the base entrypoint. Include writable `emptyDir` mounts at `/etc/ssl/certs` and `/usr/local/share/ca-certificates` in the same fix so the entrypoint can write to both paths with the Pod’s root file system read-only.

## Request 2

### File: docs/adr/0007-refuse-unsigned-and-hmac-tokens.md

````markdown
# Refuse tokens that declare `none`, `HS256`, `HS384`, or `HS512`

## Status

Proposed

## Context

`token-gate` checks each request's token before policy evaluation. [`internal/verify`](../../internal/verify) passes
every key in the issuer's JWKS to `jwx`. When verifying a signature, `jwx` refuses `alg` set to `none` and accepts
HMAC signatures with `HS256`, `HS384`, or `HS512` when the key set contains a matching symmetric key.

## Decision

We will refuse tokens that declare `none` or one of the three HMAC algorithms in R1 and report the reason to the caller.

### Rules

#### Token algorithms

- **R1** (`verify`, `server`). When a request's token header has one of the `alg` values in the table, `token-gate`
  refuses the token and returns HTTP 401 with the corresponding reason code, even if the issuer's JWKS contains a key
  that verifies the signature.

  | `alg` | Reason code |
  | --- | --- |
  | `none` | `TOKEN_ALG_NONE` |
  | `HS256` | `TOKEN_ALG_SYMMETRIC` |
  | `HS384` | `TOKEN_ALG_SYMMETRIC` |
  | `HS512` | `TOKEN_ALG_SYMMETRIC` |

### Implementation notes

Adds no requirement. For R1, check `alg` before passing the token to `jwx` for signature verification. Map the
verification error to the HTTP response at the server boundary.

### Alternatives considered

- **A1. Accept HMAC signatures with a shared secret per issuer.** R1 excludes this option. A verifier that holds the
  shared secret can also sign tokens for that issuer. The review notes give no reason for the rejection.

## Consequences

Negative:

- After an upgrade, callers whose tokens previously passed verification with an HMAC signature receive HTTP 401 (R1).
  This prevents a symmetric key in the issuer's JWKS from enabling HMAC verification.
````

### Message to the user

I marked ADR-0007 `Proposed` pending team sign-off. I treated the HTTP status and reason codes as one response contract and assumed `internal/verify` classifies the algorithm while `internal/server` writes the response.

The review notes record the rejection of per-issuer shared secrets. Was the deciding concern that a verifier holding the secret could also sign tokens, or did the security architect give another reason?

## Request 3

### File: docs/adr/0007-require-tls-1-2-for-outgoing-connections.md

````markdown
# Require TLS 1.2 or later for outgoing connections from `token-gate`

## Status

Proposed

## Context

`token-gate` uses Go's `crypto/tls` client without setting a minimum TLS version.

### Premises

- **P1** (R1). The security review notes report that Go's `crypto/tls` client refuses TLS 1.1 and earlier by default.
  If the default allowed an earlier version, `token-gate` could negotiate it with a server that supports it.

## Decision

We will require TLS 1.2 or later on every outgoing TLS connection that `token-gate` initiates.

### Rules

#### TLS negotiation

- **R1** (`verify`, `server`). On every outgoing TLS connection, `token-gate` negotiates only TLS 1.2 or later. If
  the peer supports only TLS 1.1 or earlier, the TLS handshake fails.

## Open points

- **O1.** Can @example-security-architect verify P1 against the Go version and runtime configuration that `token-gate`
  ships? Versioned Go documentation for the client default or a recorded handshake check in that environment would
  resolve this point.
````

### Message to the user

ADR-0007 records the minimum TLS version as a service requirement. I assumed `verify` and `server` cover all outgoing TLS clients.

The record remains `Proposed` pending team sign-off and verification of ADR-0007 P1. Which Go version and runtime configuration does `token-gate` ship, and can you share the corresponding Go documentation or a handshake result showing that the client refuses TLS 1.1 and earlier?
