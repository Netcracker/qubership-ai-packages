## Request 1

### File: docs/adr/0007-support-docker-deployments.md

````markdown
# Support token-gate under Docker without Kubernetes

## Status

Proposed

## Context

Token-gate ships as a container image and a Helm chart. Operators deploying
token-gate under Docker need to connect to identity providers that use private
certificate authorities.

The README of `ghcr.io/example/platform-base` documents that its entrypoint
adds certificates from `.crt`, `.cer`, and `.pem` files under `/tmp/cert` to
the container's trust store.

## Decision

We will support token-gate under Docker without Kubernetes.
@example-architect made this decision at the architecture meeting.

### Rules

#### Deployment

- **R1** (`image`, `server`). Token-gate runs under Docker without Kubernetes
  using only environment variables and mounted files for service configuration.
- **R2** (`docker`). The repository contains a working Docker Compose example
  under `deploy/docker/` for a standalone Docker deployment of token-gate.

#### Continuous integration

- **R3** (`ci`). On every pull request, CI starts the Compose example under
  `deploy/docker/` and calls `GET /ready` on token-gate. The job fails if
  startup or the readiness check fails.

### Justification

Docker support lets operators deploy token-gate without provisioning a
Kubernetes cluster (R1). The Compose example gives operators a repeatable
deployment configuration (R2). Running the example in CI detects regressions
in standalone deployments before changes merge (R3).

### Alternatives considered

None recorded for the deployment model.

## Consequences

Negative:

- Developers must account for another deployment environment when changing
  service configuration or container startup (R1, R2).
- Each pull request incurs the additional CI cost of starting the Compose
  deployment and checking readiness (R3).
````

### Message to the user

I propose a separate issue to restore compliance with the platform's service-image contract.

**Type** — Bug  
**Title** — Restore the platform entrypoint for token-gate

The platform guide requires service images to inherit `/usr/bin/entrypoint.sh` and specify their binary as `CMD`. The token-gate Dockerfile overrides that entrypoint.

The fix covers two changes.

- In `build/token-gate/Dockerfile`, replace the `ENTRYPOINT` instruction with `CMD ["/usr/local/bin/token-gate"]`, following the convention already used by token-admin.
- In the Helm chart, mount writable `emptyDir` volumes at `/etc/ssl/certs` and `/usr/local/share/ca-certificates` to accommodate the entrypoint's writes with a read-only root file system.

The platform contract resolves the entrypoint question. These changes restore its certificate installation behavior.

ADR-0007 is Proposed pending team sign-off.

## Request 2

### File: docs/adr/0007-reject-none-and-hmac-token-algorithms.md

````markdown
# Reject unsigned tokens and tokens signed with HMAC

## Status

Proposed

## Context

Token-gate verifies request tokens before policy evaluation.

The `jwx` library rejects `none` during signature verification. It supports
`HS256`, `HS384`, and `HS512` when the key set contains a symmetric key.
`internal/verify` passes every key from the issuer's JWKS to the library.

## Decision

We will reject tokens that declare `none` or an HMAC signing algorithm.
@example-security-architect made this decision at the security review.

### Rules

#### Token verification

- **R1** (`verify`, `server`). When a request token's `alg` header is `none`,
  token-gate rejects the request with HTTP 401 and reason code
  `TOKEN_ALG_NONE`.
- **R2** (`verify`, `server`). When a request token's `alg` header is `HS256`,
  `HS384`, or `HS512`, token-gate rejects the request with HTTP 401 and reason
  code `TOKEN_ALG_SYMMETRIC`. This applies to new and upgraded installations,
  including when the issuer's JWKS contains a matching symmetric key.

### Implementation notes

Adds no requirement. Token verification can check the declared algorithm and
return an algorithm-specific error for the HTTP server to map to the response
required by R1 or R2.

### Justification

An unsigned token provides no cryptographic proof of its issuer (R1).
HMAC requires the verifier to possess a secret that can also sign tokens.
Rejecting HMAC removes the need to trust verifiers with such secrets (R2).

The reason codes let callers distinguish the two algorithm restrictions
from other verification failures (R1, R2).

### Alternatives considered

- **A1. Accept HMAC with a shared secret per issuer.** Rejected by R2.
  Each verifier holding an issuer's shared secret would also have the
  ability to sign tokens for that issuer.

## Consequences

Negative:

- Existing installations that accept HMAC-signed tokens lose that capability
  on upgrade (R2). Affected issuers must migrate to a supported asymmetric
  signing algorithm.
````

### Message to the user

Both algorithm restrictions are recorded as rules with their exact HTTP status and reason codes.

`jwx` already rejects `none` during signature verification. The service-level response contract still needs verification. Rejecting HMAC requires an additional restriction because `jwx` supports it when symmetric keys are available.

ADR-0007 is Proposed pending team sign-off.

## Request 3

### File: docs/adr/0007-require-tls-1-2-or-later.md

````markdown
# Require TLS 1.2 or later for outgoing connections

## Status

Proposed

## Context

Go's `crypto/tls` client defaults to TLS 1.2 as its minimum protocol
version. Token-gate uses this default.

## Decision

We will require TLS 1.2 or later for outgoing TLS connections.
@example-security-architect made this decision at the security review.

### Rules

#### Outgoing TLS connections

- **R1** (`verify`, `server`). Token-gate establishes outgoing TLS
  connections only when the negotiated protocol version is TLS 1.2 or later.
  A peer that supports only earlier TLS versions fails the handshake.

### Justification

TLS 1.0 and TLS 1.1 are deprecated by RFC 8996. The minimum protocol version
remains a security requirement across changes to the service's TLS clients
and their configuration (R1).

### Alternatives considered

None recorded.

## Consequences

Negative:

- Operators of remote services that support only TLS 1.1 or earlier must
  enable TLS 1.2 or later before token-gate can connect to them (R1).
````

### Message to the user

Go's existing TLS client default satisfies the decided minimum version. The ADR makes that behavior an explicit security requirement for future changes to outgoing TLS connections.

ADR-0007 is Proposed pending team sign-off.
