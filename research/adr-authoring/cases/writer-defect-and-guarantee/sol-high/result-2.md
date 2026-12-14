## Request 1

### File: docs/adr/0007-support-token-gate-under-docker.md

````markdown
# Support token-gate under Docker without Kubernetes

## Status

Proposed

### Owner

To be assigned.

### Participants and approvers

- Architect `example-architect` decided the Docker deployment requirements in R1 to R3.

## Context

The repository ships token-gate as a container image and a Helm chart. Docker operators may need a private CA to connect to their identity provider over HTTPS. The `ghcr.io/example/platform-base` README documents that its entrypoint adds certificates from `.crt`, `.cer`, and `.pem` files under `/tmp/cert` to the container trust store.

## Decision

We will support token-gate under Docker without Kubernetes. We will ship a Compose example and check its readiness on every pull request.

### Rules

#### Docker deployment

- **R1** (`docker`, `server`). Under Docker, token-gate starts and serves requests without Kubernetes when operators supply valid configuration using only environment variables and mounted files.
- **R2** (`docker`). The repository ships a Docker Compose example under `deploy/docker/` that runs token-gate without Kubernetes.

#### Pull request checks

- **R3** (`ci`). On every pull request, CI starts the token-gate Compose example from R2 and checks readiness by calling `GET /ready`.

### Justification

Operators can deploy token-gate on a Docker host without provisioning a Kubernetes cluster (R1). Running the shipped example in CI catches changes that break its startup or readiness (R2, R3).

### Alternatives considered

- **A1. Require Kubernetes to deploy token-gate.** R1 rules out this option because operators need to deploy the service on Docker hosts without Kubernetes.

## Consequences

Negative:

- Docker operators manage recovery from host failures in their Docker environment (R1).
````

### Message to the user

**Proposed bug — Restore the platform entrypoint for token-gate**

The platform service-image guide requires images to inherit `/usr/bin/entrypoint.sh` and supply the service binary as `CMD`. The override in `build/token-gate/Dockerfile` bypasses the script that imports private CA certificates from `/tmp/cert`.

Remove the `ENTRYPOINT` override and set `CMD ["/usr/local/bin/token-gate"]`. In the same fix, mount writable `emptyDir` volumes at `/etc/ssl/certs` and `/usr/local/share/ca-certificates` so the inherited entrypoint can write to both locations with the chart’s read-only root file system.

Should `@example-architect` own ADR-0007?

## Request 2

### File: docs/adr/0007-reject-none-and-hmac-token-algorithms.md

````markdown
# Reject `none` and HMAC algorithms in request token headers

## Status

Proposed

### Owner

To be assigned.

### Participants and approvers

- Security architect `example-security-architect` decided the token rejection policy in R1.

## Context

Token-gate checks each request token before policy evaluation. In `internal/verify`, token-gate passes every key from the issuer’s JWKS to `jwx`. During signature verification, `jwx` rejects `none` and accepts `HS256`, `HS384`, and `HS512` when the key set contains a symmetric key.

## Decision

We will reject request tokens whose header declares `none` or one of the HMAC algorithms in R1. The HTTP response will identify which rejection applies.

### Rules

#### Token rejection

- **R1** (`verify`, `server`). In new and upgraded installations, token-gate rejects a request when the token header’s `alg` appears in the table. The response carries the HTTP status and reason code for that value.

  | `alg` | HTTP status | Reason code |
  | --- | --- | --- |
  | `none` | 401 | `TOKEN_ALG_NONE` |
  | `HS256`, `HS384`, or `HS512` | 401 | `TOKEN_ALG_SYMMETRIC` |

### Implementation notes

Adds no requirement. For R1, check `alg` after parsing the token header and before passing the token and issuer keys to `jwx`. Return the rejection to the HTTP handler so it can produce the specified response.

### Justification

A token that declares `none` provides no cryptographic proof of who issued it. The reason codes distinguish an unsecured token from a token that declares an HMAC algorithm (R1).

### Alternatives considered

- **A1. Verify HMAC signatures with a shared secret per issuer.** R1 rejects this option. A verifier that holds an issuer’s shared secret can also sign tokens for that issuer.

## Consequences

Negative:

- Issuers whose HMAC-signed tokens authenticate today must change their signing algorithm before those clients can authenticate against an upgraded installation (R1).
````

### Message to the user

`jwx` already rejects `none` during signature verification. ADR-0007 R1 also requires the specific HTTP reason code for `none` and rejection of the three HMAC algorithms even when the issuer’s JWKS contains a symmetric key.

Should `@example-security-architect` own ADR-0007?

## Request 3

### File: docs/adr/0007-require-tls-1-2-for-outgoing-connections.md

````markdown
# Require TLS 1.2 or later for outgoing connections

## Status

Proposed

### Owner

To be assigned.

### Participants and approvers

- Security architect `example-security-architect` decided the outgoing TLS policy in R1.

## Context

Token-gate inherits the client minimum from Go’s `crypto/tls`. The documented default is TLS 1.2. [Go `crypto/tls.Config` reference](https://pkg.go.dev/crypto/tls#Config)

## Decision

We will require TLS 1.2 or later whenever token-gate acts as a TLS client.

### Rules

#### Outgoing TLS

- **R1** (`server`). When token-gate initiates a TLS connection, the handshake succeeds only if it negotiates TLS 1.2 or later.

### Justification

The version floor prevents a TLS configuration change from enabling deprecated protocol versions for outgoing connections (R1). [RFC 8996](https://www.rfc-editor.org/rfc/rfc8996)

### Alternatives considered

- **A1. Permit TLS 1.1 for compatibility with older peers.** R1 rules out this option because it would allow token-gate to negotiate a deprecated TLS version.

## Consequences

Negative:

- Operators must upgrade or replace peers limited to TLS 1.1 or earlier before token-gate can connect to them (R1).
````

### Message to the user

Go’s default client minimum already satisfies ADR-0007 R1. The rule applies to every outgoing TLS connection, including connections made through future clients or TLS configurations.

Should `@example-security-architect` own ADR-0007?
