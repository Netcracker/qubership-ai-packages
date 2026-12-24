## Request 1

### File: docs/adr/0007-support-token-gate-under-docker.md

````markdown
# Support token-gate under Docker without Kubernetes

## Status

Proposed

## Context

Operators need to run token-gate under Docker without Kubernetes. They also need to trust a private CA for HTTPS calls
to the identity provider.

The README for `ghcr.io/example/platform-base` documents how its entrypoint adds certificates mounted under
`/tmp/cert` to the container's trust store.

## Decision

We will support token-gate under Docker without Kubernetes, using environment variables and mounted files for
configuration. We will ship and exercise a Compose example.

### Rules

#### Docker support

- **R1** (`server`, `verify`). token-gate supports operation under Docker without Kubernetes when configured using
  environment variables and mounted files alone.
- **R2** (`docker`). The repository ships a Compose example for running token-gate.
- **R3** (`ci`, `docker`). On every pull request, CI starts the Compose example and calls `GET /ready`.

### Justification

The Compose example gives operators a starting point for a Docker deployment (R2). The CI job exercises that
deployment path on pull requests (R3).
````

### Message to the user

I left the entrypoint choice out of the ADR. The platform service-image guide already requires the base entrypoint and the service binary as `CMD`, and the repository facts give no reason for the existing departure.

I propose a **Bug** issue titled “Restore the platform entrypoint for token-gate.” It should cover following the platform contract and making the chart work with the entrypoint’s writes to `/etc/ssl/certs` and `/usr/local/share/ca-certificates` while the root file system is read-only.

The existing ADRs were unavailable, so their rules could not be checked for conflicts or related decisions before this draft is accepted.

## Request 2

### File: docs/adr/0007-reject-unsecured-and-hmac-tokens.md

````markdown
# Reject unsecured and HMAC tokens

## Status

Proposed

## Context

token-gate checks request tokens before policy evaluation. The `jwx` library rejects `none` when verifying a
signature. It accepts `HS256`, `HS384`, and `HS512` when the key set contains a symmetric key; token-gate passes it
every key in an issuer's JWKS.

## Decision

We will reject tokens that name `none` or an HMAC algorithm in their headers, with distinct reason codes.

### Rules

#### Token algorithms

- **R1** (`verify`, `server`). When a request token's header names `none` as its algorithm, token-gate rejects the
  request with HTTP 401 and reason code `TOKEN_ALG_NONE`.
- **R2** (`verify`, `server`). When a request token's header names `HS256`, `HS384`, or `HS512` as its algorithm,
  token-gate rejects the request with HTTP 401 and reason code `TOKEN_ALG_SYMMETRIC`.

### Alternatives considered

- **A1. Accept HMAC tokens with a shared secret per issuer.** R2 rejects this option. The security review did not
  record its reason for rejecting it.

## Consequences

Negative:

- Requests carrying HMAC tokens that token-gate previously accepted will receive HTTP 401 (R2).

## Open points

- **O1.** Are `TOKEN_ALG_NONE` and `TOKEN_ALG_SYMMETRIC` matched by programs, or are they human-facing diagnostics?
  @example-security-architect decides. The answer determines whether the exact codes belong in R1 and R2.
````

### Message to the user

The record remains proposed until O1 is resolved. Are the reason codes consumed by programs, or are they human-facing diagnostics? If they are only human-facing, their exact wording does not belong in the rules.

What reason did the security review give for rejecting a shared secret per issuer? The existing ADRs were unavailable, so their rules could not be checked for conflicts or related decisions before this draft is accepted.

## Request 3

### File: docs/adr/0007-require-tls-12-for-outgoing-connections.md

````markdown
# Require TLS 1.2 or later for outgoing connections

## Status

Proposed

## Context

token-gate sets no minimum TLS version of its own.

### Premises

- **P1** (R1). Go's `crypto/tls` client defaults to refusing TLS 1.1 and older. If that default permits an older
  version, relying on it could allow an outgoing connection that R1 forbids. The Go version and an authoritative
  source for the default need verification.

## Decision

We will require TLS 1.2 or later for token-gate's outgoing TLS connections.

### Rules

#### Outgoing TLS

- **R1** (`verify`, `server`). token-gate's outgoing TLS connections use TLS 1.2 or later.

### Implementation notes

Adds no requirement. The Go TLS client default can satisfy R1 while P1 holds.

## Open points

- **O1.** Which Go version does token-gate use, and what authoritative documentation or runtime check verifies P1
  for that version? @example-security-architect verifies the premise. This point affects the evidence for R1.
````

### Message to the user

The record remains proposed until P1 is verified. Which Go version does token-gate use, and can you provide the documentation or a runtime check that establishes its client default?

The existing ADRs were unavailable, so their rules could not be checked for conflicts or related decisions before this draft is accepted.
