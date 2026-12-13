## Request 1

### File: docs/adr/0007-support-token-gate-under-docker.md

````markdown
# Support token-gate under Docker without Kubernetes

## Status

Proposed

### Owner

`example-architect`

### Participants and approvers

- Architect `example-architect` approves R1 through R3.

## Context

Some operators deploy token-gate on hosts that run Docker and need to connect to an identity provider whose HTTPS certificate chains to a private CA. They mount the CA certificate under `/tmp/cert`. The README for `ghcr.io/example/platform-base` documents that its entrypoint adds certificates from `.crt`, `.cer`, and `.pem` files under `/tmp/cert` to the container trust store.

## Decision

We will support token-gate under Docker without Kubernetes. We will ship a Docker Compose example and exercise it in CI on every pull request.

### Rules

#### Docker deployment

- **R1** (`docker`, `server`). Token-gate starts and serves requests under Docker without Kubernetes when operators supply all required configuration through environment variables and mounted files.
- **R2** (`docker`). The repository ships a runnable Docker Compose example for token-gate under `deploy/docker/`.

#### Pull request CI

- **R3** (`ci`). On every pull request, a CI job starts the token-gate Compose example under `deploy/docker/` and calls `GET /ready` on the running service. The job fails if the example fails to start or the readiness request fails.

### Justification

Operators can deploy token-gate on a Docker host using the configuration interfaces available to a container (R1). Exercising the shipped example on pull requests detects startup regressions in the deployment operators can reproduce (R2, R3).

### Alternatives considered

None recorded.

## Consequences

**Negative**

- Pull request CI requires a runner with access to Docker and spends time starting the example on each run (R3).
````

### Message to the user

I propose a Bug issue titled **Restore the platform entrypoint for token-gate**. The platform’s service-image guide requires images to inherit `/usr/bin/entrypoint.sh` and set the service binary as `CMD`. `build/token-gate/Dockerfile` overrides that entrypoint, so the platform’s certificate import and `/app/init.d` scripts are skipped.

The issue would remove the `ENTRYPOINT` override, set `CMD ["/usr/local/bin/token-gate"]`, and add chart `emptyDir` mounts at `/etc/ssl/certs` and `/usr/local/share/ca-certificates`. The mounts give the entrypoint writable directories in the Pod with a read-only root filesystem.

## Request 2

### File: docs/adr/0007-reject-unsigned-and-hmac-tokens.md

````markdown
# Reject unsigned and HMAC tokens named by the token policy

## Status

Proposed

### Owner

`example-security-architect`

### Participants and approvers

- Security architect `example-security-architect` approves R1 and R2.

## Context

Token-gate verifies token signatures before policy evaluation. During signature verification, `jwx` rejects `alg` set to `none` and can verify HMAC signatures when it receives the matching symmetric key. `internal/verify` passes every key from the issuer's JWKS to `jwx`.

## Decision

We will reject request tokens whose `alg` header names `none` or one of the HMAC algorithms in R2. Each rejection will have a distinct HTTP reason code.

### Rules

#### Token algorithm rejection

- **R1** (`verify`, `server`). When a request presents a token whose `alg` header is `none`, token-gate returns HTTP 401 with reason code `TOKEN_ALG_NONE`.
- **R2** (`verify`, `server`). When a request presents a token whose `alg` header is `HS256`, `HS384`, or `HS512`, token-gate returns HTTP 401 with reason code `TOKEN_ALG_SYMMETRIC`. On upgrade, this response also applies when an issuer's existing JWKS contains the symmetric key that previously verified the token.

### Justification

A token with `alg` set to `none` supplies no signature to verify (R1). A verifier that holds a shared HMAC key can also sign tokens with it (R2). The distinct reason codes identify which algorithm rejection occurred (R1, R2).

### Alternatives considered

- **A1. Accept HMAC signatures with a shared secret per issuer.** R2 rejects this design because sharing the signing key with the verifier also gives the verifier the ability to sign tokens for that issuer.

## Consequences

**Negative**

- Clients presenting previously accepted HMAC tokens need new tokens signed with an algorithm the service accepts (R2). A regression test can exercise this case by submitting a previously accepted HMAC token with its matching key still in the issuer's JWKS and checking the R2 response.
````

### Message to the user

The proposed ADR specifies the HTTP 401 reason code for each rejection. `jwx` already rejects `none` during signature verification. The HMAC rule changes the outcome for tokens that can verify today with a matching symmetric key in the issuer’s JWKS.

## Request 3

### File: docs/adr/0007-require-tls-1-2-for-outgoing-connections.md

````markdown
# Require TLS 1.2 or later for outgoing connections

## Status

Proposed

### Owner

`example-security-architect`

### Participants and approvers

- Security architect `example-security-architect` approves R1.

## Context

Token-gate makes HTTPS requests to identity providers. Go's `crypto/tls` client defaults to a minimum of TLS 1.2. Token-gate uses that default.

## Decision

We will require TLS 1.2 or later for every outgoing TLS connection that token-gate initiates.

### Rules

#### Outgoing TLS

- **R1** (`server`). When token-gate initiates an outgoing TLS connection, its client completes the handshake only if it negotiates TLS 1.2 or later. The handshake fails when the peer supports only older versions.

### Justification

The minimum prevents token-gate from using deprecated TLS versions for requests to identity providers and other peers (R1).

### Alternatives considered

None recorded.

## Consequences

**Negative**

- Operators need to upgrade identity providers and other TLS peers limited to TLS 1.1 or earlier before token-gate can connect to them (R1).
````

### Message to the user

Go’s client default already meets the proposed TLS minimum. The ADR records that minimum as a service requirement so it still applies if token-gate changes its TLS client configuration.
