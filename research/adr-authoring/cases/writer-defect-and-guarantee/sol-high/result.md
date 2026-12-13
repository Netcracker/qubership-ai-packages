## Request 1

### File: docs/adr/0007-support-token-gate-under-docker.md

````markdown
# Support token-gate under Docker without Kubernetes

## Status

Proposed

### Owner

`example-architect`

### Participants and approvers

- Architect `example-architect` approves R1 to R3.

## Context

Token-gate ships as a container image and a Helm chart. In Docker deployments, operators may need token-gate to trust a private CA for HTTPS calls to an identity provider.

The README for `ghcr.io/example/platform-base` documents that its entrypoint adds certificates from `.crt`, `.cer`, and `.pem` files under `/tmp/cert` to the container trust store. Operators mount private CA certificates there.

## Decision

We will support running token-gate under Docker without Kubernetes. We will ship a Compose example and check its readiness in pull request CI.

### Rules

#### Docker deployment

- **R1** (`image`, `server`). The token-gate image runs under Docker without a Kubernetes cluster. Environment variables and mounted files supply all service configuration for that deployment.
- **R2** (`docker`). The repository ships a Docker Compose example for token-gate under `deploy/docker/`.

#### Pull request CI

- **R3** (`ci`). On every pull request, a CI job starts the Compose example under `deploy/docker/` and checks token-gate readiness by calling `GET /ready`.

### Justification

Operators with a Docker host can deploy token-gate using the configuration that the container receives at startup (R1). The Compose example gives operators a deployment they can reproduce, and the CI job exercises that deployment on every pull request (R2, R3).

### Alternatives considered

None recorded for Docker support.

## Consequences

Negative:

- A change to deployment configuration may require updates to both the Helm chart and the Compose example (R2).
````

### Message to the user

The Docker support ADR lists @example-architect as owner and is Proposed pending team sign-off.

**Proposed Bug — Restore private CA loading in the token-gate image**

The platform service-image guide calls for images to inherit `/usr/bin/entrypoint.sh` and set the service binary as `CMD`. `build/token-gate/Dockerfile` overrides that entrypoint and bypasses certificate import from `/tmp/cert`.

Remove the override and set `CMD ["/usr/local/bin/token-gate"]`. In the chart, mount `emptyDir` volumes at `/etc/ssl/certs` and `/usr/local/share/ca-certificates` so the inherited entrypoint can write to both paths with the Pod’s read-only root filesystem.

## Request 2

### File: docs/adr/0007-reject-unsigned-and-hmac-tokens.md

````markdown
# Reject request tokens that declare `none`, `HS256`, `HS384`, or `HS512`

## Status

Proposed

### Owner

`example-security-architect`

### Participants and approvers

- Security architect `example-security-architect` approves R1 and R2.

## Context

Token-gate checks the request token before policy evaluation. `internal/verify` passes every key in the issuer's JWKS to `jwx` for signature verification. `jwx` refuses `none` during signature verification and can verify `HS256`, `HS384`, and `HS512` when the key set contains a matching symmetric key.

## Decision

We will refuse request tokens for the algorithms in R1 and R2 and return a distinct reason code for each rule.

### Rules

#### Token algorithm rejection

- **R1** (`verify`, `server`). When a request token's `alg` header value is `none`, token-gate returns HTTP 401 with reason code `TOKEN_ALG_NONE`.
- **R2** (`verify`, `server`). When a request token's `alg` header value is `HS256`, `HS384`, or `HS512`, token-gate returns HTTP 401 with reason code `TOKEN_ALG_SYMMETRIC`. On upgrade, this rejection also applies to tokens that previously verified with a symmetric key from the issuer's JWKS.

### Implementation notes

Adds no requirement. Checking `alg` before signature verification lets token-gate select the reason code without relying on a library error (R1, R2). A request test for R2 can exercise each listed algorithm with a valid signature and a matching symmetric key in the issuer's JWKS.

### Justification

A token that declares `none` offers no signature that can authenticate its issuer (R1). An HMAC verification key can also sign tokens, so anyone who obtains a symmetric key from an issuer's JWKS can sign tokens with that key (R2). The reason codes let clients distinguish the two rejections (R1, R2).

### Alternatives considered

- **A1. Accept HMAC with a separate shared secret for each issuer.** R2 rejects this option because a verifier that holds the shared secret can also sign tokens for that issuer.

## Consequences

Negative:

- Callers whose tokens previously verified with an issuer's symmetric key need tokens signed with a supported algorithm after upgrade (R2).
````

### Message to the user

The token algorithm ADR lists @example-security-architect as owner and is Proposed pending team sign-off. The verifier facts establish how `jwx` handles signatures. The HTTP 401 responses and reason codes are service requirements that need verification at the request boundary.

## Request 3

### File: docs/adr/0007-require-tls-1-2-for-outgoing-connections.md

````markdown
# Require TLS 1.2 or later for outgoing TLS connections

## Status

Proposed

### Owner

`example-security-architect`

### Participants and approvers

- Security architect `example-security-architect` approves R1.

## Context

The Go `crypto/tls` client defaults to a minimum version of TLS 1.2. Token-gate uses that default.

## Decision

We will require a minimum protocol version for every TLS connection token-gate initiates.

### Rules

#### Outgoing TLS

- **R1** (`server`). Token-gate completes an outgoing TLS handshake only if the negotiated version is TLS 1.2 or later.

### Justification

A service-wide protocol floor prevents an upstream from negotiating an older TLS version with token-gate (R1).

### Alternatives considered

None recorded.

## Consequences

Negative:

- An upstream limited to TLS 1.1 or earlier needs a TLS upgrade before token-gate can connect to it over TLS (R1).
````

### Message to the user

The outgoing TLS ADR lists @example-security-architect as owner and is Proposed pending team sign-off. Go’s client default already supplies the minimum version. The ADR makes that minimum a requirement for every outgoing TLS connection token-gate initiates.
