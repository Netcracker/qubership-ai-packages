## Request 1

### File: docs/adr/0007-support-token-gate-under-docker-without-kubernetes.md

````markdown
# Support `token-gate` under Docker without Kubernetes

## Status

Proposed

## Context

The repository ships a [Compose example](../../deploy/docker/) for `token-gate`. On every pull request, a
[CI workflow](../../.github/workflows/) starts the example and calls `GET /ready`.

## Decision

We will support running `token-gate` under Docker without Kubernetes. Operators will configure the service
using environment variables and mounted files alone.

### Rules

#### Docker deployment

- **R1** (`image`, `server`). The `token-gate` container runs under Docker without a Kubernetes cluster or
  any Kubernetes service.
- **R2** (`image`, `server`). Under Docker, operators can supply all configuration that `token-gate` requires
  through environment variables and mounted files alone.

### Confirmation

- **R1**: the pull request workflow that starts the Compose example in `deploy/docker/` and calls `GET /ready`
  checks that the example reaches readiness under Docker.
- **R2**: the same workflow checks that the configuration supplied by the Compose example suffices for startup.
````

### Message to the user

I propose a **Bug** titled **Restore private CA support in the `token-gate` image**. The platform guide requires service images to keep the base entrypoint and set the service binary as `CMD`. The `token-gate` Dockerfile overrides the entrypoint, so the container skips the certificate installation that the base image promises for `/tmp/cert`.

The fix is to inherit `/usr/bin/entrypoint.sh` and set `CMD ["/usr/local/bin/token-gate"]`. Include `emptyDir` mounts at `/etc/ssl/certs` and `/usr/local/share/ca-certificates` in the same issue so the entrypoint can write to both directories with the chart’s read-only root filesystem.

I treated the Compose example and pull request job as evidence of Docker support. The notes establish that CI calls `GET /ready`, but they leave the response check and the example’s configuration sources unspecified. I would narrow the confirmation entries to the observed checks until those details are verified.

## Request 2

### File: docs/adr/0007-reject-unsigned-tokens-and-hmac-signatures.md

````markdown
# Reject tokens that declare `none` or an HMAC signature algorithm

## Status

Proposed

## Context

`internal/verify` passes every key in the issuer’s JSON Web Key Set (JWKS) to `jwx`. During signature
verification, `jwx` rejects `alg` set to `none`. It can verify an HMAC signature when the key set contains
a symmetric key.

## Decision

We will reject tokens that declare `none`, `HS256`, `HS384`, or `HS512` in the `alg` header field and
return a reason code that distinguishes the two cases.

### Rules

#### Token verification

- **R1** (`verify`). The verifier rejects a token whose `alg` header field is `none`, `HS256`, `HS384`, or
  `HS512`, regardless of the keys in the issuer’s JWKS. This rule applies on upgrade to existing installations,
  including those that previously accepted HMAC signatures.

#### HTTP response

- **R2** (`server`). When the verifier rejects a token because of its `alg` header field, the server returns
  HTTP 401 with the reason code for that value.

  | `alg` | Reason code |
  | --- | --- |
  | `none` | `TOKEN_ALG_NONE` |
  | `HS256`, `HS384`, or `HS512` | `TOKEN_ALG_SYMMETRIC` |

### Implementation notes

Adds no requirement. Check `alg` before passing the token and keys to `jwx`. Return a distinct error for
each case in R2 so the server can select the reason code without parsing a library error message.

### Justification

A token that declares `none` provides no signature to verify. With HMAC, anyone who holds the verification
key can also sign tokens. Rejecting both cases keeps the issuer’s choice of keys from enabling either form
of authentication (R1).

### Alternatives considered

- **A1. Accept HMAC signatures with a shared secret per issuer.** R1 rules out this option. A separate
  secret for each issuer would still give every holder of that secret the ability to sign tokens for
  that issuer.

## Consequences

Negative:

- On upgrade, callers whose issuers use HMAC lose access with those tokens (R1, R2). Their issuers need
  to switch to a signature algorithm that the service accepts.
````

### Message to the user

The security review records the rejection of a shared secret per issuer. I inferred the rationale from the fact that anyone who can verify an HMAC signature with the secret can also sign tokens. Was that @example-security-architect’s reason for rejecting the option?

## Request 3

### File: docs/adr/0007-require-tls-1-2-or-later-for-outgoing-connections.md

````markdown
# Require TLS 1.2 or later for outgoing connections

## Status

Proposed

## Context

`token-gate` uses the default minimum version of Go’s `crypto/tls` client.

### Premises

- **P1** (R1). The [Go documentation for `tls.Config.MinVersion`](https://pkg.go.dev/crypto/tls#Config)
  identifies TLS 1.2 as the default minimum. If the client default allowed an older version, `token-gate`
  could complete a handshake below the minimum in R1 without a change to the service.

## Decision

We will require TLS 1.2 or later on every outgoing TLS connection from `token-gate`.

### Rules

#### Outgoing TLS connections

- **R1** (`server`). When `token-gate` initiates a TLS connection, the client completes the handshake only
  with TLS 1.2 or later. If the peer offers only TLS 1.1 or earlier, the handshake fails.
````

### Message to the user

I used the `server` layer for the outgoing TLS requirement. The repository description gives no location for the client configuration. Does `internal/server` control all outgoing TLS connections, or does `internal/verify` also configure a client?

The security architect chose the minimum version. Go’s default already enforces it, so the ADR leaves the choice of whether to set `MinVersion` explicitly to the implementation.
