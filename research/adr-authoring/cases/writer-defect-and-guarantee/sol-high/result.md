## Request 1

### File: docs/adr/0007-support-standalone-docker-deployments.md

````markdown
# Support token-gate under Docker without Kubernetes

## Status

Proposed

### Owner

`example-architect`

### Participants and approvers

- Architect `example-architect` decided R1 through R3.

## Context

token-gate ships as a container image and a Helm chart. Operators who use a private CA for their identity provider need the container to trust that CA for outgoing HTTPS requests.

The `ghcr.io/example/platform-base` README documents how its entrypoint adds certificates from `.crt`, `.cer`, and `.pem` files under `/tmp/cert` to the container trust store.

## Decision

We will support running token-gate under Docker without Kubernetes. We will publish a Compose example and exercise it on every pull request.

### Rules

#### Standalone deployment

- **R1** (`docker`, `server`). Operators can start and configure token-gate under Docker without Kubernetes using only environment variables and mounted files for configuration.
- **R2** (`docker`). The repository ships a Compose example under `deploy/docker/` that demonstrates a standalone token-gate deployment.

#### Pull-request check

- **R3** (`ci`). On every pull request, CI starts the Compose example under `deploy/docker/` and sends `GET /ready` to the running token-gate instance. The job fails if the example fails to start or the endpoint fails to report readiness.

### Confirmation

- **R1**. The pull-request job that sends `GET /ready` to the Compose deployment exercises startup and readiness for the configuration in the example.

### Justification

Operators can use the same container image on Docker hosts without provisioning a Kubernetes cluster (R1). Running the published example in CI exposes startup regressions in the configuration operators use as a starting point (R2, R3).

### Alternatives considered

None recorded.

## Consequences

Negative:

- Changes to startup configuration can require maintenance in both the Helm chart and the Compose example (R1, R2).
````

### Message to the user

ADR-0007 records standalone Docker support, the Compose example, and its pull-request readiness check.

**Proposed Bug issue — Restore the platform entrypoint for token-gate**

The platform’s service-image guide requires images to inherit `/usr/bin/entrypoint.sh` and set the service binary as `CMD`. `build/token-gate/Dockerfile` overrides that entrypoint, so it skips the platform’s certificate import from `/tmp/cert`.

Replace the override with `CMD ["/usr/local/bin/token-gate"]`. In the Helm chart, mount writable `emptyDir` volumes at `/etc/ssl/certs` and `/usr/local/share/ca-certificates` so the inherited entrypoint can update the trust store with a read-only root file system.

## Request 2

### File: docs/adr/0007-reject-unsigned-and-hmac-tokens.md

````markdown
# Reject unsigned and HMAC request tokens

## Status

Proposed

### Owner

`example-security-architect`

### Participants and approvers

- Security architect `example-security-architect` decided R1 and R2.

## Context

token-gate checks each request token before policy evaluation. Its signature verifier uses `jwx`, which rejects `alg: none` during signature verification. `jwx` can verify HMAC signatures when given a symmetric key, and `internal/verify` passes it every key in the issuer’s JWKS.

## Decision

We will reject request tokens whose headers name `none` or one of the three HMAC algorithms covered by R2. Each category will have a distinct HTTP reason code.

### Rules

#### Request token algorithms

- **R1** (`verify`, `server`). When a request token’s `alg` header is `none`, token-gate rejects the request with HTTP 401 and reason code `TOKEN_ALG_NONE`.
- **R2** (`verify`, `server`). When a request token’s `alg` header is `HS256`, `HS384`, or `HS512`, token-gate rejects the request with HTTP 401 and reason code `TOKEN_ALG_SYMMETRIC`. The same response applies after upgrade to tokens the installation previously accepted under any of these algorithms.

### Implementation notes

Adds no requirement. Inspect the `alg` header before signature verification and pass the rejection category to the HTTP layer for R1 and R2.

### Justification

An unsigned token provides no cryptographic proof of who issued it (R1). Rejecting the HMAC algorithms in R2 lets token-gate enforce the policy even when an issuer publishes a symmetric key. Distinct reason codes let clients identify which algorithm policy rejected their request (R1, R2).

### Alternatives considered

- **A1. Accept HMAC tokens using a shared secret per issuer.** R2 rejects this design. A verifier that holds an issuer’s shared secret can also sign tokens for that issuer.

## Consequences

Negative:

- Clients that previously authenticated with HMAC tokens need their issuer to issue tokens using a supported signing algorithm to continue authenticating (R2).
````

### Message to the user

`jwx` already rejects `none` during signature verification. The service still needs to confirm that clients receive HTTP 401 with `TOKEN_ALG_NONE`. For HMAC, the case to cover is a token whose signature verifies against a symmetric key in the issuer’s JWKS. The service must return HTTP 401 with `TOKEN_ALG_SYMMETRIC` in that case too.

## Request 3

### File: docs/adr/0007-require-tls-1-2-for-outgoing-connections.md

````markdown
# Require TLS 1.2 or later for outgoing connections

## Status

Proposed

### Owner

`example-security-architect`

### Participants and approvers

- Security architect `example-security-architect` decided R1.

## Context

Go’s `crypto/tls` client defaults to a minimum version of TLS 1.2. token-gate inherits that default. [Go `crypto/tls.Config` documentation](https://pkg.go.dev/crypto/tls#Config)

## Decision

We will enforce a minimum TLS version on outgoing connections from token-gate.

### Rules

#### Outgoing TLS

- **R1** (`server`). When token-gate initiates a TLS connection, its client negotiates TLS 1.2 or later or fails the handshake.

### Justification

TLS 1.0 and TLS 1.1 are deprecated. A service-level minimum preserves the protocol floor when an outgoing client or its TLS configuration changes (R1). [RFC 8996](https://www.rfc-editor.org/rfc/rfc8996)

### Alternatives considered

None recorded.

## Consequences

Negative:

- An identity provider limited to TLS 1.1 or earlier needs a TLS upgrade before token-gate can connect to it over HTTPS (R1).
````

### Message to the user

Go’s client default already satisfies the TLS 1.2 minimum. ADR-0007 makes that minimum a service requirement for outgoing TLS connections.
