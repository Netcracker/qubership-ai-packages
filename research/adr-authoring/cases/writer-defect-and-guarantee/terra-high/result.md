## Request 1

### File: docs/adr/0007-support-token-gate-under-docker.md

````markdown
# Support token-gate under Docker without Kubernetes

## Status

Proposed

## Context

Operators running token-gate under Docker may need to trust a private CA for HTTPS calls to the identity provider.

## Decision

We will support token-gate under Docker without Kubernetes, using environment variables and mounted files for
configuration. We will ship a Compose example and exercise it in CI.

### Rules

#### Docker deployment

- **R1** (`docker`). The repository provides a Compose example that runs token-gate without Kubernetes.
- **R2** (`image`). A token-gate container can be configured using environment variables and mounted files alone.
- **R3** (`ci`). On every pull request, a CI job starts the Compose example and calls `GET /ready` on token-gate.

### Justification

The Compose example gives operators a starting point for running the service without Kubernetes (R1). The CI job
exercises that deployment path on pull requests (R3).
````

### Message to the user

I propose a separate **Bug** issue: **Restore the platform entrypoint for token-gate**. The platform service-image guide says to retain the base entrypoint and put the service binary in `CMD`; the token-gate image overrides it without a recorded reason. The issue should also cover the writable certificate-store locations needed by the chart’s read-only root filesystem. The base image’s certificate import behavior belongs to its contract, so it is not a new ADR rule.

The existing records and reading guide were not supplied, so their metadata style, overlapping rules, and guide requirements still need review before the record is merged.

## Request 2

### File: docs/adr/0007-reject-none-and-hmac-token-algorithms.md

````markdown
# Reject unsigned and HMAC-signed tokens

## Status

Proposed

## Context

`internal/verify` uses `jwx` for signature verification. The library refuses `none` during signature verification
and accepts `HS256`, `HS384`, and `HS512` when the key set contains a symmetric key. The verifier passes the keys
in an issuer's JWKS to the library.

## Decision

We will reject tokens that name `none` or an HMAC algorithm in their headers.

### Rules

#### Token algorithms

- **R1** (`verify`, `server`). When a token header names `none` as its algorithm, token-gate refuses the token with
  HTTP 401 and reason code `TOKEN_ALG_NONE`.
- **R2** (`verify`, `server`). When a token header names `HS256`, `HS384`, or `HS512` as its algorithm, token-gate
  refuses the token with HTTP 401 and reason code `TOKEN_ALG_SYMMETRIC`.

### Alternatives considered

- **A1. Accept HMAC with a shared secret per issuer.** The security review rejected this option (R2).

## Consequences

Negative:

- Issuers whose tokens use `HS256`, `HS384`, or `HS512` need another signing algorithm for token-gate (R2).

## Open points

- **O1.** Are `TOKEN_ALG_NONE` and `TOKEN_ALG_SYMMETRIC` machine-consumed reason codes, or diagnostic text for people?
  The security architect decides. The answer affects whether the exact codes belong in R1 and R2.
````

### Message to the user

The reason codes are retained pending the answer to ADR-0007 O1. If no program consumes them, their exact wording belongs in the implementation rather than the ADR. The notes do not state why the security review rejected per-issuer HMAC secrets; what reason should the record give?

The existing records and reading guide were not supplied, so their metadata style and any overlapping rules still need review before the record is merged.

## Request 3

### File: docs/adr/0007-use-tls-12-or-later-for-outgoing-connections.md

````markdown
# Use TLS 1.2 or later for outgoing connections

## Status

Proposed

## Context

Token-gate sets no minimum TLS version of its own.

### Premises

- **P1** (R1). Go's `crypto/tls` client defaults to a minimum of TLS 1.2. If that default permits an older version,
  outgoing connections that rely on it could negotiate a version forbidden by R1.

## Decision

We will use TLS 1.2 or later for outgoing TLS connections.

### Rules

#### Outgoing TLS

- **R1** (`server`). Token-gate negotiates TLS 1.2 or later on every outgoing TLS connection.

## Open points

- **O1.** Which Go version and `crypto/tls` documentation or runtime check establish P1 for token-gate's deployment?
  The security architect verifies the premise. P1 affects R1.
````

### Message to the user

ADR-0007 O1 blocks acceptance until the Go version and evidence for the client default are verified. The rule’s `server` layer is provisional: the supplied facts do not identify every component that creates outgoing TLS connections.

The existing records and reading guide were not supplied, so their metadata style and any overlapping rules still need review before the record is merged.
