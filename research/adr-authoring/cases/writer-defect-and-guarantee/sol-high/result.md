## Request 1

### File: docs/adr/0007-support-docker-deployments.md

````markdown
# Support token-gate deployments under Docker

## Status

Proposed

## Context

Token-gate ships as a container image and a Helm chart.

Some Docker operators use identity providers whose HTTPS certificates are issued by a private CA. The README of
`ghcr.io/example/platform-base` documents that its entrypoint adds certificates from `.crt`, `.cer`, and `.pem`
files under `/tmp/cert` to the container's trust store.

## Decision

We will support Docker as a deployment environment for token-gate without requiring Kubernetes.

### Rules

#### Deployment

- **R1** (`image`, `server`). Token-gate runs under Docker without Kubernetes and is configurable through
  environment variables and mounted files alone.
- **R2** (`docker`). The repository ships a Compose example for token-gate under `deploy/docker/`.

#### Continuous integration

- **R3** (`ci`). On every pull request, CI starts the Compose example and fails the job if `GET /ready`
  fails to report readiness.

### Justification

Docker support lets operators deploy token-gate on hosts without a Kubernetes cluster (R1). The Compose example
provides a deployment reference for operators (R2). Running the example in CI detects deployment regressions
before changes merge (R3).

### Alternatives considered

The meeting notes record no alternative deployment model.

## Consequences

Negative:

- Running the Compose example consumes CI runner time on every pull request (R3).
````

### Message to the user

ADR-0007 records @example-architect's Docker support decision.

The platform's service-image guide already requires the inherited entrypoint. I propose opening the following issue to resolve the departure from that contract.

**Type:** Bug  
**Title:** Restore the platform entrypoint in the token-gate image

- Replace the `ENTRYPOINT` instruction in `build/token-gate/Dockerfile` with `CMD ["/usr/local/bin/token-gate"]`.
- Add `emptyDir` volumes at `/etc/ssl/certs` and `/usr/local/share/ca-certificates` in the Helm chart to accommodate certificate installation with a read-only root file system.
- Verify that mounting a private CA certificate under `/tmp/cert` establishes trust for HTTPS connections to the identity provider.

## Request 2

### File: docs/adr/0007-refuse-unsigned-and-hmac-tokens.md

````markdown
# Refuse unsigned tokens and tokens signed with HMAC

## Status

Proposed

## Context

Token-gate verifies token signatures using `jwx`. The library refuses to verify signatures when the token's
`alg` header is `none`. It supports HMAC signature verification when the key set contains a suitable symmetric
key. Token-gate passes every key from the issuer's JWKS to the library.

## Decision

We will refuse tokens that declare an unsigned or HMAC signature algorithm.

### Rules

#### Token verification

- **R1** (`verify`, `server`). Token-gate refuses a request token whose `alg` header is `none` before policy
  evaluation. The response has HTTP status 401 and reason code `TOKEN_ALG_NONE`.
- **R2** (`verify`, `server`). Token-gate refuses a request token whose `alg` header is `HS256`, `HS384`, or
  `HS512` before policy evaluation, regardless of the issuer's JWKS. The response has HTTP status 401 and
  reason code `TOKEN_ALG_SYMMETRIC`. This rule also applies to existing installations on upgrade.

### Implementation notes

Adds no requirement. Check the declared algorithm before invoking signature verification and propagate the
corresponding reason code to the HTTP response (R1, R2).

### Justification

An unsigned token provides no cryptographic proof of its origin (R1). HMAC uses the same secret for signing
and verification. Refusing HMAC avoids the need to share signing secrets with token-gate (R2).

### Alternatives considered

- **A1. Accept HMAC with a shared secret per issuer.** R2 excludes this option. Sharing signing secrets
  increases the number of systems responsible for protecting them.

## Consequences

Negative:

- Existing installations that rely on HMAC-signed tokens lose compatibility with those tokens on upgrade (R2).
````

### Message to the user

ADR-0007 records both rejection rules and their reason codes as decided by @example-security-architect. Although `jwx` already refuses `none` during signature verification, the service must guarantee the specified HTTP response and reason code.

## Request 3

### File: docs/adr/0007-require-tls-1-2-or-later.md

````markdown
# Require TLS 1.2 or later for outgoing connections

## Status

Proposed

## Context

Go's `crypto/tls` client defaults to TLS 1.2 as its minimum supported version. Token-gate uses this default.

## Decision

We will require TLS 1.2 or later for every outgoing TLS connection.

### Rules

#### TLS negotiation

- **R1** (`verify`, `server`). Token-gate refuses to negotiate TLS versions earlier than TLS 1.2 on every
  TLS connection it initiates.

### Implementation notes

Adds no requirement. Rely on the defaults of `crypto/tls` where they satisfy R1.

### Justification

A minimum TLS version prevents negotiation of obsolete protocol versions even if the TLS client's defaults
change (R1).

### Alternatives considered

The security review notes record no alternative.

## Consequences

Negative:

- Remote servers that support only TLS 1.1 or earlier remain incompatible with token-gate (R1).
````

### Message to the user

ADR-0007 records @example-security-architect's minimum TLS version decision. Go's existing default satisfies the rule, so no code change is required.
