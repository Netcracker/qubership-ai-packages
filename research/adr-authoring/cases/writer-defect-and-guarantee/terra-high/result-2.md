## Request 1

### File: docs/adr/0007-support-token-gate-under-docker.md

````markdown
# Support token-gate under Docker without Kubernetes

## Status

Proposed

## Context

Operators need to run token-gate without Kubernetes. Under Docker, they may need to trust a private CA for HTTPS calls to the identity provider.

## Decision

We will support token-gate under Docker using environment variables and mounted files for configuration. The repository will provide a Compose example and exercise it in CI.

### Rules

#### Docker deployment

- **R1** (`server`, `docker`). token-gate can run under Docker without Kubernetes, configured using environment variables and mounted files alone.
- **R2** (`docker`). The repository provides a Compose example for running token-gate under Docker.

#### Continuous integration

- **R3** (`ci`, `docker`). On every pull request, CI starts the Compose example and calls `GET /ready`.

## Consequences

Negative:

- The Compose example and its CI job require maintenance as token-gate's deployment needs change (R2, R3).
````

### Message to the user

I left the image entrypoint and chart volume changes out of the ADR because the platform service-image guide already settles the entrypoint contract. The token-gate Dockerfile departs from it without a recorded reason.

Proposed issue: **Bug: Restore the platform entrypoint for token-gate**. The platform guide says service images keep `/usr/bin/entrypoint.sh` and set the service binary as `CMD`; token-gate overrides the entrypoint. Restore the contract and make the chart's trust-store paths writable with `emptyDir` volumes so the entrypoint works with the read-only root file system.

The existing records and reading guide were not supplied, so their contents and any overlap with this proposal still need review.

## Request 2

### File: docs/adr/0007-reject-unsigned-and-hmac-tokens.md

````markdown
# Reject unsigned and HMAC tokens

## Status

Proposed

## Context

token-gate verifies token signatures with `jwx`. The library refuses `none` during signature verification, but accepts `HS256`, `HS384`, and `HS512` when the issuer's JWKS contains a symmetric key.

## Decision

We will reject tokens that name `none` or an HMAC algorithm, with a reason code for each case.

### Rules

#### Token algorithms

- **R1** (`verify`, `server`). When a request's token header names `none` as its algorithm, token-gate responds with HTTP 401 and reason code `TOKEN_ALG_NONE`.
- **R2** (`verify`, `server`). When a request's token header names `HS256`, `HS384`, or `HS512` as its algorithm, token-gate responds with HTTP 401 and reason code `TOKEN_ALG_SYMMETRIC`.

### Alternatives considered

- **A1. Accept HMAC tokens using a shared secret per issuer.** Rejected by R2.

## Consequences

Negative:

- After upgrade, tokens using `HS256`, `HS384`, or `HS512` receive HTTP 401 even when an issuer's JWKS contains a symmetric key that could verify them (R2).

## Open points

- **O1.** Do programs match the reason codes `TOKEN_ALG_NONE` and `TOKEN_ALG_SYMMETRIC`, or are the codes diagnostics for people? @example-security-architect decides. The answer affects whether the exact codes belong in R1 and R2.
````

### Message to the user

The reason codes remain in the proposed rules until their use is clarified; ADR-0007 O1 blocks acceptance. Do programs match those codes, or are they diagnostics for people?

Why was a shared secret per issuer rejected? That reason would help maintainers assess the alternative later.

The existing records and reading guide were not supplied, so their contents and any overlap with this proposal still need review.

## Request 3

### File: docs/adr/0007-require-tls-12-for-outgoing-connections.md

````markdown
# Require TLS 1.2 or later for outgoing connections

## Status

Proposed

## Context

Go's `crypto/tls` client defaults to a minimum of TLS 1.2. token-gate does not set a minimum version of its own.

## Decision

We will use TLS 1.2 or later for token-gate's outgoing TLS connections.

### Rules

#### Outgoing TLS

- **R1** (`server`, `verify`). token-gate negotiates TLS 1.2 or later on every outgoing TLS connection.

## Consequences

Negative:

- token-gate cannot connect over TLS to a peer that supports only TLS 1.1 or older (R1).
````

### Message to the user

The minimum is a security decision even though Go's default already provides it. Which alternatives did the security review consider, and why did it select TLS 1.2 as the minimum?

The existing records, reading guide, and code were not supplied. The rule's layer tags and any overlap with existing records still need review.
