## Request 1

### File: docs/adr/0007-support-docker-without-kubernetes.md

````markdown
# Support token-gate under Docker without Kubernetes

## Status

Proposed

### Owner

`@example-architect`

### Participants and approvers

- `@example-architect`, architect, decided R1 through R3.

## Context

Docker operators connecting to an identity provider that uses a private CA need the container to trust that CA. The README for `ghcr.io/example/platform-base` documents how its entrypoint adds certificates from `.crt`, `.cer`, and `.pem` files under `/tmp/cert` to the container trust store.

## Decision

We will support token-gate under Docker without Kubernetes and verify the shipped Compose example on every pull request.

### Rules

#### Docker deployment

- **R1** (`image`, `docker`, `server`). Token-gate runs under Docker without Kubernetes. It takes its service configuration only from environment variables and mounted files in that deployment.
- **R2** (`docker`). The repository ships a Compose example under `deploy/docker/` that starts token-gate without Kubernetes.

#### Pull request checks

- **R3** (`ci`). On every pull request, CI starts the Compose example under `deploy/docker/` and calls `GET /ready` on token-gate. The job fails if the example cannot start or the readiness request does not receive a successful HTTP response.

### Justification

Operators who deploy with Docker can run token-gate on a host without a Kubernetes cluster (R1). The Compose example gives operators a configuration they can run directly (R2). Running it on pull requests catches startup and readiness regressions before release (R3).

### Alternatives considered

- **A1. Support Kubernetes deployments only.** Rejected by R1. Operators using Docker would need a Kubernetes cluster to run the service.

## Consequences

**Negative**

- Changes to service configuration can require coordinated updates to the Compose example (R1, R2).
- Pull request CI needs a Docker runner and time to start the Compose deployment (R3).
````

### Message to the user

ADR-0007 is **Proposed**, with `@example-architect` listed as its owner.

**Proposed bug issue — Restore the platform entrypoint for token-gate.** The platform’s service-image guide requires images to inherit `/usr/bin/entrypoint.sh` and set the service binary as `CMD`. The override in `build/token-gate/Dockerfile` skips the startup script that installs certificates mounted under `/tmp/cert`.

Remove the `ENTRYPOINT` override and set `CMD ["/usr/local/bin/token-gate"]`. In the Helm chart, mount writable `emptyDir` volumes at `/etc/ssl/certs` and `/usr/local/share/ca-certificates` so the inherited entrypoint can update the trust store with a read-only root filesystem.

## Request 2

### File: docs/adr/0007-reject-unsigned-and-hmac-tokens.md

````markdown
# Reject unsigned tokens and tokens that use HMAC

## Status

Proposed

### Owner

`@example-security-architect`

### Participants and approvers

- `@example-security-architect`, security architect, decided R1 and R2.

## Context

Token-gate verifies request tokens before policy evaluation. During signature verification, `jwx` rejects tokens whose `alg` header is `none`. It can verify signatures made with `HS256`, `HS384`, or `HS512` when the key set contains the matching symmetric key. `internal/verify` passes `jwx` every key in the issuer’s JWKS.

## Decision

We will reject requests that present an unsigned token or a token that uses one of the HMAC algorithms in R2. The response will identify the reason for rejection.

### Rules

#### Token algorithm rejection

- **R1** (`verify`, `server`). If a request presents a token whose `alg` header is `none`, token-gate rejects the request with HTTP 401 and reason code `TOKEN_ALG_NONE`.
- **R2** (`verify`, `server`). If a request presents a token whose `alg` header is `HS256`, `HS384`, or `HS512`, token-gate rejects the request with HTTP 401 and reason code `TOKEN_ALG_SYMMETRIC`. Upgraded installations reject these requests even when the issuer’s JWKS contains the matching symmetric key.

### Implementation notes

Adds no requirement. The verifier can classify the `alg` header before selecting an issuer key. The HTTP handler can map each verification result to the response specified by R1 or R2.

### Justification

An unsigned token provides no cryptographic proof of its issuer (R1). Distinct reason codes let callers identify which algorithm policy caused the rejection (R1, R2).

### Alternatives considered

- **A1. Accept HMAC with a shared secret per issuer.** Rejected by R2. Any verifier that holds an issuer’s shared secret can also sign tokens for that issuer.

## Consequences

**Negative**

- After an upgrade, clients of issuers that sign with `HS256`, `HS384`, or `HS512` receive HTTP 401 until those issuers switch to a supported signing algorithm and issue new tokens (R2).
````

### Message to the user

ADR-0007 is **Proposed**, with `@example-security-architect` listed as its owner. The HMAC rule uses the token’s `alg` header to select the rejection reason, including when the issuer’s JWKS contains a matching key.

## Request 3

### File: docs/adr/0007-require-tls-1-2-for-outgoing-connections.md

````markdown
# Require TLS 1.2 or later for outgoing connections

## Status

Proposed

### Owner

`@example-security-architect`

### Participants and approvers

- `@example-security-architect`, security architect, decided R1.

## Context

Token-gate makes HTTPS requests to identity providers. Go’s `crypto/tls` client defaults to a minimum of TLS 1.2, and token-gate uses that default. [Go `crypto/tls` documentation](https://pkg.go.dev/crypto/tls#Config)

## Decision

We will require TLS 1.2 or later on outgoing TLS connections initiated by token-gate.

### Rules

#### Outgoing TLS

- **R1** (`verify`, `server`). Every outgoing TLS connection that token-gate initiates must negotiate TLS 1.2 or later. The handshake fails if the peer supports only earlier versions.

### Justification

The minimum version keeps token-gate from negotiating deprecated TLS versions when its client configuration or dependencies change (R1). [RFC 8996](https://www.rfc-editor.org/rfc/rfc8996)

### Alternatives considered

- **A1. Permit TLS 1.0 or TLS 1.1 for legacy peers.** Rejected by R1. The service would allow peers to negotiate deprecated protocol versions.

## Consequences

**Negative**

- An identity provider that supports only TLS 1.1 or earlier needs a TLS upgrade before token-gate can reach it over HTTPS (R1).
````

### Message to the user

ADR-0007 is **Proposed**, with `@example-security-architect` listed as its owner. Go’s client default already satisfies the TLS minimum.
