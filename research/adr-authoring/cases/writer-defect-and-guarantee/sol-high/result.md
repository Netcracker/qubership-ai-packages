## Request 1

### File: docs/adr/0007-support-token-gate-under-docker.md

````markdown
# Support `token-gate` under Docker without Kubernetes

## Status

Proposed

## Context

Operators who run `token-gate` under Docker need to trust a private CA for HTTPS calls to the identity provider.
They mount the CA certificate under `/tmp/cert`, as they do for other platform images.

### Goals

- **G1**. Let operators use the same private CA certificate mount for `token-gate` as for other platform images.

## Decision

We will support `token-gate` under Docker without Kubernetes, using only environment variables and mounted files
for configuration. We will ship a Compose example and exercise it on every pull request.

### Rules

#### Docker deployment

- **R1** (`docker`). Operators can configure and run `token-gate` under Docker without Kubernetes using only
  environment variables and mounted files for configuration.
- **R2** (`docker`). The repository ships a Docker Compose example for `token-gate` under `deploy/docker/`.

#### Pull request checks

- **R3** (`ci`). On every pull request, a CI job starts the Compose example under `deploy/docker/` and calls
  `GET /ready` on `token-gate`.

### Confirmation

- **R1**: The pull request job that starts the [Compose example](../../deploy/docker/) and calls `GET /ready`
  exercises the configuration in that example.
````

### Message to the user

I left the entrypoint question and the chart changes out of ADR-0007 because the platform guide already specifies how service images start. I propose one **Bug** titled **Restore the platform entrypoint for `token-gate` and make its certificate directories writable in Helm**.

[`build/token-gate/Dockerfile`](../../build/token-gate/Dockerfile) overrides the platform entrypoint, so the script that imports certificates from `/tmp/cert` never runs during normal startup. The platform guide calls for retaining `/usr/bin/entrypoint.sh` and setting `CMD ["/usr/local/bin/token-gate"]`.

The same fix needs `emptyDir` volumes at `/etc/ssl/certs` and `/usr/local/share/ca-certificates` in the chart. The entrypoint writes to both directories, and the Pod runs with a read-only root filesystem.

## Request 2

### File: docs/adr/0007-reject-unsigned-and-hmac-tokens.md

````markdown
# Reject tokens that specify `none`, `HS256`, `HS384`, or `HS512`

## Status

Proposed

## Context

`internal/verify` passes every key in the issuer's JWKS to `jwx`. When verifying a signature, `jwx` rejects
`alg` set to `none`. It accepts `HS256`, `HS384`, and `HS512` when the key set contains a symmetric key.

## Decision

We will reject tokens that specify `none`, `HS256`, `HS384`, or `HS512` in the `alg` header and return a distinct
reason code for each class of rejection.

### Rules

#### Token verification

- **R1** (`verify`, `server`). When a request carries a token with one of the following `alg` header values,
  `token-gate` rejects the request before policy evaluation and returns HTTP 401 with the corresponding reason
  code. This applies even when the issuer's JWKS contains a matching symmetric key.

  | `alg` | Reason code |
  | --- | --- |
  | `none` | `TOKEN_ALG_NONE` |
  | `HS256` | `TOKEN_ALG_SYMMETRIC` |
  | `HS384` | `TOKEN_ALG_SYMMETRIC` |
  | `HS512` | `TOKEN_ALG_SYMMETRIC` |

#### Upgrades

- **R2** (`verify`). On upgrade, `token-gate` stops accepting tokens signed with `HS256`, `HS384`, or `HS512`
  for every existing issuer, including issuers whose JWKS already contains the signing key.

### Implementation notes

Adds no requirement. For R1, check `alg` before passing the token to `jwx` for signature verification. Return
a distinct error for each class of rejection so the HTTP handler can select the reason code.

### Alternatives considered

- **A1. Accept HMAC signatures with a shared secret per issuer.** The security review rejected this option
  (R1, R2). A verifier that holds an issuer's shared secret can also sign tokens that verify with that secret.
  The review notes give no reason for the rejection.

## Consequences

Negative:

- Clients that rely on an issuer's HMAC signatures lose access on upgrade (R2). The issuer must switch to a
  signature algorithm that `token-gate` accepts. In return, `token-gate` no longer accepts tokens signed
  with a secret shared between the issuer and the verifier.
````

### Message to the user

I treated the rejection as applying immediately on upgrade, including to issuers that already use HMAC. Does that match the rollout you agreed on, or did you intend a transition period?

What reason did the security review give for rejecting a shared secret per issuer? The ADR describes the signing capability that comes with the secret, but the notes leave the review’s rationale open.

## Request 3

### File: docs/adr/0007-require-tls-1-2-for-outgoing-connections.md

````markdown
# Require TLS 1.2 or later for outgoing connections

## Status

Proposed

## Context

`token-gate` uses the default minimum version of Go's `crypto/tls` client.

### Premises

- **P1** (R1). The [Go documentation for `crypto/tls.Config.MinVersion`](https://pkg.go.dev/crypto/tls#Config)
  specifies TLS 1.2 as the default minimum. If the Go runtime used by `token-gate` lowered that default,
  the client could negotiate TLS 1.1 or earlier without a change to the service code.

## Decision

We will require TLS 1.2 or later for every outgoing TLS connection from `token-gate`.

### Rules

#### TLS negotiation

- **R1** (`verify`, `server`). For every outgoing TLS connection, `token-gate` completes the handshake only
  with TLS 1.2 or later. If the peer offers only TLS 1.1 or earlier, `token-gate` fails the handshake.
````

### Message to the user

I used `verify` and `server` for ADR-0007 R1 because the rule covers all outgoing TLS connections and the guide lists both service layers. The repository description gives no location for the client configuration.

The security architect chose the minimum TLS version. Go’s default already meets it, so the ADR leaves the choice of how to enforce it open.
