## Request 1

### File: docs/adr/0007-support-docker-deployment.md

````markdown
# Support token-gate under Docker without Kubernetes

## Status

Proposed

## Context

Operators need to configure token-gate and supply files when running it under Docker without Kubernetes.

## Decision

We will support token-gate under Docker without Kubernetes and ship a Compose example with a pull request check.

### Rules

#### Docker deployment

- **R1** (`image`, `docker`). token-gate runs under Docker without Kubernetes, configured through environment variables and mounted files alone.
- **R2** (`docker`). The repository ships a Compose example under `deploy/docker/`.

#### Pull request check

- **R3** (`ci`, `docker`). A CI job starts the Compose example and calls `GET /ready` on every pull request.

## Consequences

Negative:

- The Compose example and its CI job need maintenance alongside the service and its image (R2, R3).
````

### Message to the user

I proposed a Bug issue: **Restore the platform entrypoint in the token-gate image**. The platform service-image guide says to retain `/usr/bin/entrypoint.sh` and set the service binary as `CMD`, but the token-gate Dockerfile overrides the entrypoint. The issue should also cover the writable certificate-store paths needed by the chart’s read-only root filesystem. The base image’s certificate handling is a platform contract, so I did not add it as a decision in the ADR.

The existing records were not supplied. Before acceptance, check them for rules that overlap with ADR-0007.

## Request 2

### File: docs/adr/0007-refuse-unsigned-and-hmac-tokens.md

````markdown
# Refuse unsigned and HMAC tokens

## Status

Proposed

## Context

`jwx` refuses `none` when it verifies a signature. It accepts `HS256`, `HS384`, and `HS512` when the key set contains a symmetric key. `internal/verify` passes it every key in an issuer's JWKS.

## Decision

We will refuse tokens that name `none` or an HMAC algorithm in their headers.

### Rules

#### Token algorithms

- **R1** (`verify`, `server`). When a token's header names the algorithm `none`, token-gate refuses the token with HTTP 401 and reason code `TOKEN_ALG_NONE`.
- **R2** (`verify`, `server`). When a token's header names `HS256`, `HS384`, or `HS512`, token-gate refuses the token with HTTP 401 and reason code `TOKEN_ALG_SYMMETRIC`.

### Alternatives considered

- **A1. Accept HMAC tokens using a shared secret per issuer.** The security architect rejected this option (R2).

## Consequences

Negative:

- Issuers using the HMAC algorithms in R2 need another signing algorithm to use token-gate.

## Open points

- **O1.** Do programs match the reason codes in R1 and R2, or are they diagnostics for people? @example-security-architect decides whether their exact values are part of the interface.
- **O2.** Why was a shared secret per issuer rejected? @example-security-architect can provide the reason for A1.
````

### Message to the user

Are `TOKEN_ALG_NONE` and `TOKEN_ALG_SYMMETRIC` matched by programs, or are they diagnostics for people? Why did the review reject a shared secret per issuer?

The existing records were not supplied. Before acceptance, check them for overlapping rules. The record remains proposed while its open points are unresolved.

## Request 3

### File: docs/adr/0007-require-tls-12-for-outgoing-connections.md

````markdown
# Require TLS 1.2 or later for outgoing connections

## Status

Proposed

## Context

token-gate sets no minimum TLS version of its own. The security review notes that Go's `crypto/tls` client refuses TLS 1.1 and older by default.

## Decision

We will use TLS 1.2 or later for outgoing TLS connections.

### Rules

#### Outgoing TLS

- **R1** (`verify`, `server`). For each outgoing TLS connection, token-gate refuses to negotiate a TLS version earlier than TLS 1.2.

### Implementation notes

Adds no requirement. The Go client default described in Context can satisfy R1; an explicit minimum is another way to satisfy it.
````

### Message to the user

The TLS minimum is a security decision even though the Go client default already provides it. Before acceptance, check the existing records for overlapping rules and confirm which repository layers contain outgoing TLS clients; the supplied facts do not identify all of them. The Go version and the source for its default were not supplied.
