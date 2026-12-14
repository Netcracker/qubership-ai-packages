## Request 1

### File: docs/adr/0007-support-docker-without-kubernetes.md

````markdown
# Support token-gate under Docker without Kubernetes

## Status

Proposed

### Owner

`example-architect`

### Participants and approvers

- Architect `example-architect` made the Docker deployment decision.

## Context

Token-gate ships as a container image and a Helm chart. Some Docker operators use an identity provider whose HTTPS endpoint requires a private CA. The `ghcr.io/example/platform-base` README documents that its entrypoint adds certificates from `.crt`, `.cer`, and `.pem` files under `/tmp/cert` to the container trust store.

## Decision

We will support standalone Docker deployments of token-gate, ship a Compose example, and check its readiness on every pull request.

### Rules

#### Docker deployment

- **R1** (`image`). The token-gate image runs under Docker without Kubernetes and takes all deployment configuration from environment variables and mounted files.
- **R2** (`docker`). The repository ships a Docker Compose example for token-gate under `deploy/docker/`.

#### Pull request checks

- **R3** (`ci`). On every pull request, CI starts the Compose example under `deploy/docker/` and calls `GET /ready` on token-gate. The job fails if the example fails to start or the readiness check fails.

### Justification

Operators can deploy the token-gate image on a Docker host without provisioning Kubernetes (R1). Running the shipped example in CI exposes startup and readiness regressions on the same deployment path that operators use (R2, R3).

### Alternatives considered

None recorded.

## Consequences

Negative:

- Every pull request run incurs the time and resources needed to start a Docker deployment and check its readiness (R3).
````

### Message to the user

ADR-0007 records the Docker support decision. I listed @example-architect as owner and used `Proposed` pending team sign-off.

I propose a **Bug** titled **Restore the platform entrypoint for the token-gate image**. The platform guide requires service images to inherit `/usr/bin/entrypoint.sh` and set their binary as `CMD`. `build/token-gate/Dockerfile` overrides the entrypoint, bypassing certificate import from `/tmp/cert`.

Restore the inherited entrypoint and set `CMD ["/usr/local/bin/token-gate"]`. Include Helm `emptyDir` mounts at `/etc/ssl/certs` and `/usr/local/share/ca-certificates` so the entrypoint can write to both paths while the Pod’s root file system is read-only.

## Request 2

### File: docs/adr/0007-reject-none-and-hmac-token-algorithms.md

````markdown
# Reject request tokens that declare `none`, `HS256`, `HS384`, or `HS512`

## Status

Proposed

### Owner

`example-security-architect`

### Participants and approvers

- Security architect `example-security-architect` made the token algorithm decision.

## Context

Token-gate verifies request tokens before policy evaluation. The `jwx` library rejects `none` during signature verification. It can verify `HS256`, `HS384`, and `HS512` when the key set contains a matching symmetric key. `internal/verify` passes every key from the issuer's JWKS to `jwx`.

## Decision

We will reject request tokens that declare an algorithm covered by R1 or R2 and return an HTTP reason code that identifies the rejection.

### Rules

#### Token algorithm rejection

- **R1** (`verify`, `server`). When a request token's `alg` header is `none`, token-gate rejects the request with HTTP 401 and reason code `TOKEN_ALG_NONE`.
- **R2** (`verify`, `server`). When a request token's `alg` header is `HS256`, `HS384`, or `HS512`, token-gate rejects the request with HTTP 401 and reason code `TOKEN_ALG_SYMMETRIC`. On upgrade, the same rejection applies to tokens that previously verified with a symmetric key from the issuer's JWKS.

### Implementation notes

Adds no requirement. Check the parsed `alg` header before signature verification and map each rejection to its HTTP status and reason code in R1 or R2.

### Justification

An unsigned token supplies no cryptographic proof of who issued it (R1). With HMAC, a verifier that holds the verification key can also sign tokens (R2).

### Alternatives considered

- **A1. Accept HMAC with a shared secret per issuer.** R2 rejects this design. A separate secret per issuer limits which issuer a leaked secret affects, and holders of that secret can still sign tokens for that issuer.

## Consequences

Negative:

- Clients that use HMAC-signed tokens accepted by an existing deployment need tokens signed with a supported algorithm before upgrading to avoid authentication failures (R2).
````

### Message to the user

ADR-0007 records both HTTP 401 reason codes and the rejection of per-issuer HMAC secrets. The existing `jwx` rejection of `none` happens during signature verification. The ADR specifies the response callers must receive. I listed @example-security-architect as owner and used `Proposed` pending team sign-off.

## Request 3

### File: docs/adr/0007-require-tls-1-2-for-outgoing-connections.md

````markdown
# Require TLS 1.2 or later for outgoing connections

## Status

Proposed

### Owner

`example-security-architect`

### Participants and approvers

- Security architect `example-security-architect` made the outgoing TLS decision.

## Context

Token-gate opens outgoing TLS connections, including HTTPS connections to identity providers. It uses the default minimum version of Go's `crypto/tls` client, which is TLS 1.2. [Go `crypto/tls` configuration](https://pkg.go.dev/crypto/tls#Config)

## Decision

We will require TLS 1.2 or later on outgoing TLS connections that token-gate initiates.

### Rules

#### Outgoing TLS

- **R1** (`server`). Token-gate completes an outgoing TLS handshake only if the negotiated protocol is TLS 1.2 or later.

### Justification

The version floor excludes TLS 1.0 and TLS 1.1, which the IETF deprecated (R1). [RFC 8996](https://www.rfc-editor.org/rfc/rfc8996)

### Alternatives considered

None recorded.

## Consequences

Negative:

- Operators of identity providers that support only TLS 1.1 or earlier must enable a newer TLS version before token-gate can connect (R1).
````

### Message to the user

ADR-0007 records the TLS version floor as a service requirement. Go’s client default already satisfies it. I listed @example-security-architect as owner and used `Proposed` pending team sign-off.
