## Request 1

### File: docs/adr/0007-support-docker-without-kubernetes.md

````markdown
# Support token-gate under Docker without Kubernetes

## Status

Proposed

### Owner

@example-architect

### Participants and approvers

- Architect, @example-architect: decided the Docker support requirements.

## Context

Operators need to run token-gate under Docker without Kubernetes. They also need to trust a private CA for HTTPS calls to
the identity provider.

The README of `ghcr.io/example/platform-base` states that its entrypoint adds certificates in `.crt`, `.cer`, and `.pem`
files under `/tmp/cert` to the container trust store, runs scripts in `/app/init.d`, and then runs its arguments.

## Decision

We will support token-gate under Docker without Kubernetes, using environment variables and mounted files for
configuration. We will ship and exercise a Compose example for that deployment.

### Rules

#### Docker support

- **R1** (`image`, `server`). Operators can configure and run token-gate under Docker without Kubernetes, using
  environment variables and mounted files alone.
- **R2** (`docker`). The repository includes a Compose example under `deploy/docker/` that runs token-gate without
  Kubernetes.
- **R3** (`ci`). On every pull request, a CI job starts the Compose example under `deploy/docker/` and calls
  `GET /ready` on token-gate.

### Justification

Docker support lets operators deploy token-gate without Kubernetes (R1, R2). Exercising the example on pull requests
checks that the documented deployment can start and reach the readiness endpoint (R2, R3).

### Alternatives considered

None recorded.

## Consequences

Negative:

- The Compose example and its CI job need maintenance alongside the service.
````

### Message to the user

Propose a **Bug** issue titled **Restore the platform entrypoint for token-gate**. The platform service-image guide says to keep the base entrypoint and set the service binary as `CMD`, but `build/token-gate/Dockerfile` replaces the entrypoint. The fix also needs `emptyDir` volumes at `/etc/ssl/certs` and `/usr/local/share/ca-certificates` in the chart, whose root file system is read-only.

ADR 0007 is proposed pending sign-off. Please check records 0001–0006 for overlapping rules before acceptance; their contents were not available here.

## Request 2

### File: docs/adr/0007-reject-unsigned-and-hmac-tokens.md

````markdown
# Reject unsigned and HMAC tokens

## Status

Proposed

### Owner

@example-security-architect

### Participants and approvers

- Security architect, @example-security-architect: decided the token algorithm requirements.

## Context

`internal/verify` uses `jwx` for signature verification and passes it every key in an issuer's JWKS. When verifying a
signature, `jwx` refuses `none` and accepts `HS256`, `HS384`, and `HS512` when the key set contains a symmetric key.

## Decision

We will reject tokens that name `none` or an HMAC algorithm in their header, with a reason code for each category.

### Rules

#### Token algorithms

- **R1** (`verify`, `server`). When a request's token header names `none` as its algorithm, token-gate rejects the
  request with HTTP 401 and reason code `TOKEN_ALG_NONE`.
- **R2** (`verify`, `server`). When a request's token header names `HS256`, `HS384`, or `HS512` as its algorithm,
  token-gate rejects the request with HTTP 401 and reason code `TOKEN_ALG_SYMMETRIC`.

### Implementation notes

Adds no requirement. Apply the algorithm check before signature verification so that the service can report the
reason codes in R1 and R2 even when signature verification would also reject the token.

### Justification

Rejecting `none` requires a signature for these tokens (R1). Rejecting the listed HMAC algorithms prevents a symmetric
key in an issuer's JWKS from enabling those algorithms (R2).

### Alternatives considered

- **A1. Accept HMAC tokens using a shared secret per issuer.** Rejected by R2: the service would accept algorithms
  that the security review excludes.

## Consequences

Negative:

- Issuers using the HMAC algorithms in R2 need to change their token signing configuration before their tokens can be
  used with token-gate.
- Existing callers may receive different reason codes for rejected tokens. The effect on callers that match those codes
  depends on whether the codes are a published interface.

## Open points

- **O1.** Are `TOKEN_ALG_NONE` and `TOKEN_ALG_SYMMETRIC` stable codes that programs match, or diagnostic text for
  people? @example-security-architect decides. The answer affects the exact-code requirements in R1 and R2.
````

### Message to the user

ADR 0007 is proposed. Are `TOKEN_ALG_NONE` and `TOKEN_ALG_SYMMETRIC` stable codes that programs match, or diagnostic text for people? That answer blocks acceptance.

Please also check records 0001–0006 for overlapping token rules before acceptance; their contents were not available here.

## Request 3

### File: docs/adr/0007-require-tls-12-for-outgoing-connections.md

````markdown
# Require TLS 1.2 or later for outgoing connections

## Status

Proposed

### Owner

@example-security-architect

### Participants and approvers

- Security architect, @example-security-architect: decided the outgoing TLS requirement.

## Context

Go's `crypto/tls` client refuses TLS 1.1 and older by default. Token-gate sets no minimum TLS version of its own.

## Decision

We will use TLS 1.2 or later for token-gate's outgoing TLS connections.

### Rules

#### Outgoing TLS

- **R1** (`server`, `verify`). Token-gate negotiates TLS 1.2 or later on every outgoing TLS connection.

### Implementation notes

Adds no requirement. Go's client default can meet R1; changes to TLS configuration or the Go dependency need to
preserve the required minimum.

### Justification

The minimum excludes older TLS versions from outgoing connections (R1).

### Alternatives considered

None recorded.

## Consequences

Negative:

- An endpoint that supports only TLS 1.1 or older cannot establish a TLS connection with token-gate.
````

### Message to the user

ADR 0007 is proposed pending sign-off. Please check records 0001–0006 for overlapping TLS rules and confirm that the `server` and `verify` layers cover all outgoing TLS clients; the repository contents were not available here.
