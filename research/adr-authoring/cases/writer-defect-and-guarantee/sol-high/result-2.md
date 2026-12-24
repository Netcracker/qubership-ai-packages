## Request 1

### File: docs/adr/0007-run-token-gate-under-docker.md

````markdown
# Support running token-gate under Docker without Kubernetes

## Status

Proposed

## Context

token-gate ships as a container image and a Helm chart. Operators who run the service under Docker need to trust a
private CA for HTTPS calls to their identity provider.

### Goals

- **G1**. Let operators use the platform's convention for mounting a private CA certificate under `/tmp/cert`.

## Decision

We will support running token-gate under Docker without Kubernetes and check the Compose example on every pull request.

### Rules

#### Docker deployment

- **R1** (`image`, `server`). The token-gate image can start the service and reach readiness under Docker without
  Kubernetes, using only environment variables and mounted files for configuration.
- **R2** (`docker`). The repository ships a Compose example under `deploy/docker/` that runs token-gate under Docker
  without Kubernetes.

#### Pull request checks

- **R3** (`ci`). On every pull request, a CI job starts the Compose example under `deploy/docker/` and sends
  `GET /ready` to the token-gate instance it started.
````

### Message to the user

I kept ADR-0007 `Proposed` pending team sign-off. The platform’s service image guide already settles the entrypoint question. It calls for retaining the base image’s entrypoint and setting the service binary as `CMD`. I left the entrypoint and the chart changes out of the ADR because they restore that contract.

I propose one **Bug** titled **Restore the platform entrypoint for token-gate and make its trust store writable in the chart**.

`build/token-gate/Dockerfile` overrides the entrypoint, so the container skips certificate installation and the scripts in `/app/init.d`. Set `CMD ["/usr/local/bin/token-gate"]` and inherit `/usr/bin/entrypoint.sh`. The base image README specifies that the script adds certificates from `.crt`, `.cer`, and `.pem` files under `/tmp/cert` to the trust store before running the service.

Include `emptyDir` mounts at `/etc/ssl/certs` and `/usr/local/share/ca-certificates` in the same bug. The entrypoint writes to both directories, and the chart sets the Pod’s root file system to read-only.

## Request 2

### File: docs/adr/0007-reject-unsigned-and-hmac-tokens.md

````markdown
# Reject tokens that declare `none` or an HMAC signature algorithm

## Status

Proposed

## Context

token-gate checks each request's token before policy evaluation. The verifier passes every key in the issuer's JWKS
to `jwx`. During signature verification, `jwx` rejects `alg` set to `none` and accepts `HS256`, `HS384`, and `HS512`
when the key set contains a symmetric key.

## Decision

We will reject requests with unsigned or HMAC-signed tokens and return a distinct reason code for each case.

### Rules

#### Token verification

- **R1** (`verify`, `server`). When the token header sets `alg` to `none`, token-gate rejects the request with
  HTTP 401 and reason code `TOKEN_ALG_NONE`.
- **R2** (`verify`, `server`). When the token header sets `alg` to `HS256`, `HS384`, or `HS512`, token-gate rejects
  the request with HTTP 401 and reason code `TOKEN_ALG_SYMMETRIC`. This applies on upgrade even if the issuer's JWKS
  contains the symmetric key that verifies the signature.

### Implementation notes

Adds no requirement. For R1 and R2, check `alg` before passing the token to `jwx` for signature verification. Return
the reason code from the verifier so the HTTP handler can report it with the rejection.

### Alternatives considered

- **A1. Accept HMAC signatures with a shared secret per issuer.** The security review rejected this option (R2).
  Anyone who holds the secret to verify an issuer's tokens can also sign tokens for that issuer.

## Consequences

Negative:

- After an upgrade, clients that use a valid HMAC signature and a matching symmetric key in the issuer's JWKS lose
  access (R2). This prevents possession of a shared secret from granting authority to sign tokens that token-gate
  accepts.
````

### Message to the user

I kept ADR-0007 `Proposed` pending team sign-off. I interpreted the HMAC rejection as applying to the declared `alg` even when the signature fails verification. The notes record the rejection of shared secrets but give no rationale. I inferred the rationale from the fact that an HMAC verifier can also sign tokens.

Did @example-security-architect intend `TOKEN_ALG_SYMMETRIC` for every token declaring one of the three HMAC algorithms, or only for tokens with a valid HMAC signature? What reason did the review give for rejecting shared secrets?

## Request 3

### File: docs/adr/0007-minimum-tls-version-for-outgoing-connections.md

````markdown
# Require TLS 1.2 or later for outgoing connections

## Status

Proposed

## Context

token-gate uses Go's `crypto/tls` client and leaves `MinVersion` unset.

### Premises

- **P1** (R1). The default client minimum in Go's `crypto/tls` is TLS 1.2. If a Go update lowered that default,
  token-gate could negotiate TLS 1.1 or earlier with a server that supports an older version.
  [Go documentation for `tls.Config.MinVersion`](https://pkg.go.dev/crypto/tls#Config.MinVersion)

## Decision

We will require TLS 1.2 or later on every outgoing TLS connection from token-gate.

### Rules

#### Outgoing TLS connections

- **R1** (`server`). For every outgoing TLS connection, token-gate negotiates TLS 1.2 or later. If the peer offers
  only versions earlier than TLS 1.2, the TLS handshake fails.
````

### Message to the user

I kept ADR-0007 `Proposed` pending team sign-off. The security architect chose the minimum version, so ADR-0007 R1 applies even though Go already enforces it by default. I treated the unset `MinVersion` as an implementation detail and recorded the default as ADR-0007 P1.
