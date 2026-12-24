## Request 1

### File: docs/adr/0007-support-token-gate-on-docker-without-kubernetes.md

````markdown
# Support `token-gate` on Docker without Kubernetes

## Status

Proposed

## Context

Operators running `token-gate` on Docker need to trust a private CA for HTTPS calls to the identity provider.
They mount the CA certificate under `/tmp/cert`.

## Decision

We will support running `token-gate` on Docker without Kubernetes and check the repository's Compose example
on every pull request.

### Rules

#### Docker deployment

- **R1** (`server`, `image`). Operators can configure and run `token-gate` on Docker without Kubernetes using
  only environment variables and mounted files.
- **R2** (`docker`). The repository ships a Docker Compose example under `deploy/docker/` that runs `token-gate`
  without Kubernetes using only environment variables and mounted files for configuration.

#### Pull request checks

- **R3** (`ci`). On every pull request, a CI job starts the Compose example under `deploy/docker/` and calls
  `GET /ready` on `token-gate`.
````

### Message to the user

I propose one **Bug** issue titled **Restore private CA support for `token-gate` by using the platform entrypoint**. The platform guide requires service images to keep the base entrypoint and set the service binary as `CMD`. The override in `build/token-gate/Dockerfile` bypasses certificate installation, and there’s no recorded reason for the exception.

The issue should cover both changes:

- Keep `/usr/bin/entrypoint.sh` and set `CMD ["/usr/local/bin/token-gate"]` so the entrypoint installs certificates from `/tmp/cert` before starting the service.
- Mount `emptyDir` volumes at `/etc/ssl/certs` and `/usr/local/share/ca-certificates` so the entrypoint can write to both directories with the Pod’s read-only root file system.

The platform contract settles the entrypoint question. I left the fix and its chart changes out of the ADR for that reason.

## Request 2

### File: docs/adr/0007-reject-unsigned-and-hmac-tokens.md

````markdown
# Reject tokens that declare `none`, `HS256`, `HS384`, or `HS512` as their algorithm

## Status

Proposed

## Context

`internal/verify` passes every key in the issuer's JWKS to `jwx`. During signature verification, `jwx`
refuses `alg` set to `none`. When the key set contains a symmetric key, `jwx` accepts `HS256`, `HS384`,
and `HS512`.

## Decision

We will reject unsigned tokens and tokens that declare any of the three HMAC algorithms under review.
The HTTP response will distinguish the two cases by reason code.

### Rules

#### Token rejection

- **R1** (`verify`, `server`). When a request token's header sets `alg` to `none`, `token-gate` rejects the
  request with HTTP 401 and reason code `TOKEN_ALG_NONE`.
- **R2** (`verify`, `server`). When a request token's header sets `alg` to `HS256`, `HS384`, or `HS512`,
  `token-gate` rejects the request with HTTP 401 and reason code `TOKEN_ALG_SYMMETRIC`, even if the
  signature verifies against a key in the issuer's JWKS. This also applies on upgrade to installations
  that previously accepted such tokens.

### Implementation notes

Adds no requirement. For R1 and R2, check the header's `alg` value before passing the token to `jwx` for
signature verification. This lets the server distinguish the two cases even when verification would fail
for another reason.

### Alternatives considered

- **A1. Accept HMAC tokens using a shared secret per issuer.** R2 rules this out. The security review
  notes give no reason for the rejection.

## Consequences

Negative:

- After an upgrade, clients that rely on a symmetric key in the issuer's JWKS for any of the three
  algorithms lose access with those tokens (R2).
````

### Message to the user

I treated the reason codes as part of the HTTP response contract. The review notes leave the rationale for rejecting shared secrets open. What led @example-security-architect to reject a separate HMAC secret per issuer?

## Request 3

### File: docs/adr/0007-require-tls-1-2-for-outgoing-connections.md

````markdown
# Require TLS 1.2 or later for outgoing connections

## Status

Proposed

## Context

`token-gate` leaves the minimum TLS version unset in its Go client configuration.

### Premises

- **P1** (R1). The security review notes report that Go's `crypto/tls` client refuses TLS 1.1 and older
  by default. If the default minimum drops below TLS 1.2, `token-gate` could negotiate an older version
  with a peer that supports it.

## Decision

We will require TLS 1.2 or later on every outgoing TLS connection from `token-gate`.

### Rules

#### Outgoing TLS connections

- **R1** (`server`, `verify`). When `token-gate` initiates a TLS connection, the handshake succeeds only
  if the negotiated version is TLS 1.2 or later. If the peer offers only TLS 1.1 or older, the handshake
  fails.

## Open points

- **O1.** Can @example-security-architect verify P1 for the Go version and runtime configuration used to
  ship `token-gate`? The evidence can be version-specific Go documentation for the client default or a
  recorded handshake test in that environment showing that the client refuses TLS 1.1 and older.
````

### Message to the user

The TLS minimum is a security decision. I treated Go’s default as the premise behind the existing implementation and used both `server` and `verify` for the service-wide rule. The repository description leaves the locations of the outgoing TLS clients unspecified.

ADR-0007 O1 blocks acceptance. Which Go version and runtime configuration does `token-gate` ship with, and what documentation or handshake results confirm the client’s minimum there?
