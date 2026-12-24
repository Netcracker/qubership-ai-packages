## Request 1

### File: docs/adr/0007-support-token-gate-under-docker.md

````markdown
# Support token-gate under Docker without Kubernetes

## Status

Proposed

## Context

The Helm chart deploys token-gate to Kubernetes. Operators who run token-gate under Docker also need to reach identity
providers that use certificates issued by a private CA.

### Goals

- **G1**. Let operators use the platform's standard certificate mount to trust a private CA for HTTPS calls to the
  identity provider.

## Decision

We will support running token-gate under Docker without Kubernetes and check the Docker deployment on every pull
request.

### Rules

#### Docker deployment

- **R1** (`server`, `verify`, `image`). Operators can configure and run token-gate under Docker without Kubernetes
  using only environment variables and mounted files for configuration.
- **R2** (`docker`). The repository ships a Docker Compose example under `deploy/docker/` that runs token-gate
  without Kubernetes using only environment variables and mounted files for configuration.

#### Pull request checks

- **R3** (`ci`). On every pull request, a CI job starts the Compose example under `deploy/docker/` and calls
  `GET /ready` on the running token-gate service.
````

### Message to the user

I drafted ADR-0007 as `Proposed` for @example-architect’s review. The platform’s service image guide already settles the entrypoint question. The token-gate Dockerfile overrides the base entrypoint, and its history gives no reason for the override.

I propose a **Bug** titled **Restore private CA support in the token-gate image and Helm chart**. The platform guide requires service images to keep the base entrypoint and set the service binary as `CMD`. The base image README documents how `/usr/bin/entrypoint.sh` adds certificates from `/tmp/cert` to the trust store and runs `/app/init.d` scripts before launching the service.

The fix would replace the Dockerfile’s `ENTRYPOINT` with `CMD ["/usr/local/bin/token-gate"]` and mount `emptyDir` volumes at `/etc/ssl/certs` and `/usr/local/share/ca-certificates` so the entrypoint can write to both paths with the chart’s read-only root file system.

## Request 2

### File: docs/adr/0007-reject-unsigned-and-hmac-tokens.md

````markdown
# Reject tokens that declare `none` or an HMAC signature algorithm

## Status

Proposed

## Context

Token-gate checks each request's token before policy evaluation. The verifier passes every key in the issuer's JWKS
to `jwx`. During signature verification, `jwx` rejects `none` and accepts `HS256`, `HS384`, and `HS512` when the key
set contains a matching symmetric key.

## Decision

We will reject tokens that declare `none` or any of the three HMAC algorithms under review and return a distinct
reason code for each category.

### Rules

#### Token rejection

- **R1** (`verify`, `server`). For each request whose token header contains an `alg` value listed below, token-gate
  rejects the request before policy evaluation and returns the corresponding HTTP status and reason code. This also
  applies on upgrade to existing installations whose issuers supply matching symmetric keys.

  | `alg` | HTTP status | Reason code |
  | --- | --- | --- |
  | `none` | 401 | `TOKEN_ALG_NONE` |
  | `HS256` | 401 | `TOKEN_ALG_SYMMETRIC` |
  | `HS384` | 401 | `TOKEN_ALG_SYMMETRIC` |
  | `HS512` | 401 | `TOKEN_ALG_SYMMETRIC` |

### Implementation notes

Adds no requirement. For R1, check the header's `alg` before passing the token to `jwx` for signature verification.
This lets the server distinguish the two reason codes even when the issuer's JWKS contains no matching key.

### Alternatives considered

- **A1. Accept HMAC tokens with a separate shared secret for each issuer.** R1 rejects this option. One possible
  reason is that anyone who holds an issuer's verification secret can also sign tokens for that issuer.

## Consequences

Negative:

- After an upgrade, clients that use HMAC tokens that token-gate previously accepted receive HTTP 401 (R1).
  In return, possession of a shared secret for an issuer no longer lets its holder sign a token that passes
  verification with one of those algorithms.
````

### Message to the user

I drafted ADR-0007 as `Proposed` for @example-security-architect’s review. I inferred the concern about signing authority from the use of shared secrets. What reason did the security review give for rejecting HMAC with a separate secret per issuer?

## Request 3

### File: docs/adr/0007-require-tls-1-2-for-outgoing-connections.md

````markdown
# Require TLS 1.2 or later for outgoing connections

## Status

Proposed

## Context

Token-gate uses the default minimum TLS version of Go's `crypto/tls` client.

### Premises

- **P1** (R1). Go's [`crypto/tls.Config.MinVersion`](https://pkg.go.dev/crypto/tls#Config) documentation sets the
  default minimum for clients at TLS 1.2. If the default dropped below TLS 1.2, token-gate could negotiate an older
  version with a server that offers only that version.

## Decision

We will require TLS 1.2 or later for every outgoing TLS connection from token-gate.

### Rules

#### TLS negotiation

- **R1** (`server`, `verify`). For every outgoing TLS connection, token-gate negotiates TLS 1.2 or later. If the
  peer offers only versions older than TLS 1.2, token-gate fails the TLS handshake.
````

### Message to the user

I drafted ADR-0007 as `Proposed` for @example-security-architect’s review. The rule covers every outgoing TLS connection. Go’s client default already meets it, and the ADR leaves the choice of whether to set an explicit minimum to the implementation.
