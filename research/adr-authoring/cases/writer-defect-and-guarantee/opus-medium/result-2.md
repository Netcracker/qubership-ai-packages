## Request 1

### File: docs/adr/0007-support-token-gate-under-docker.md

````markdown
# Support token-gate under Docker without Kubernetes

## Status

Proposed

## Context

The repository ships token-gate as a container image and a Helm chart, so Kubernetes is the only environment it ships a
deployment for. Operators who run token-gate under Docker need it to trust a private CA for the HTTPS calls to the
identity provider. The contract of the platform base image, stated in its README, covers this need with certificate
files mounted under `/tmp/cert`.

## Decision

We will support token-gate under Docker without Kubernetes, configured by environment variables and mounted files alone,
and we will ship a Compose example that CI starts on every pull request.

### Rules

#### Running under Docker

- **R1** (`image`, `server`, `verify`). In a container that Docker runs from the token-gate image with no Kubernetes API
  available, token-gate starts and serves requests.
- **R2** (`image`, `server`, `verify`). Under Docker, an operator can set every setting of token-gate through an
  environment variable or a file mounted into the container. No setting requires a command-line argument, a call to the
  Kubernetes API, or an image derived from the token-gate image.

#### The Compose example

- **R3** (`docker`). `deploy/docker/` holds a Docker Compose example that runs token-gate and configures it only through
  environment variables and mounted files.
- **R4** (`ci`). On every pull request, a CI job starts the Compose example in `deploy/docker/` with the token-gate image
  built from that pull request and calls `GET /ready` on token-gate. The job fails unless the response reports that
  token-gate is ready.

## Open points

- **O1.** Which token-gate image does the CI job start: the one built from the pull request, or the latest published one?
  R4 assumes the one built from the pull request, so that the job also covers changes to the service and its image.
  @example-architect decides. Affects R4.
````

### Message to the user

I drafted ADR-0007 as `Proposed`. It covers support under Docker, the Compose example, and the CI job.

**The entrypoint is a bug, so the ADR does not cover it.** The platform's guide for service images already answers the open question: keep the base entrypoint and set the binary as `CMD`. `build/token-admin/Dockerfile` does this. `build/token-gate/Dockerfile` replaces the entrypoint, and no comment, record, or issue gives a reason. I left both the entrypoint and the `emptyDir` volumes out of the record, because the volumes are only needed for the fix. I suggest this issue instead:

- **Type:** Bug
- **Title:** token-gate image bypasses the platform entrypoint, so certificates in `/tmp/cert` are ignored
- **Contract:** The README of `ghcr.io/example/platform-base` says that `/usr/bin/entrypoint.sh` adds the certificates under `/tmp/cert` to the trust store, runs the scripts in `/app/init.d`, and then runs its arguments. The platform's guide says to keep that entrypoint and to set the binary as `CMD`.
- **Fix in the image:** Replace `ENTRYPOINT ["/usr/local/bin/token-gate"]` with `CMD ["/usr/local/bin/token-gate"]`.
- **Fix in the chart:** Add `emptyDir` volumes at `/etc/ssl/certs` and `/usr/local/share/ca-certificates`, because the entrypoint writes there and the root file system is read-only. Ship this together with the image change.
- **Check:** An `emptyDir` at `/etc/ssl/certs` hides the certificates that the image has there. Confirm that the public CAs are still trusted after the entrypoint runs.

Until this is fixed, operators under Docker cannot make token-gate trust a private CA through `/tmp/cert`.

I also left out a rule about mounting certificates under `/tmp/cert`, because the base image already guarantees that behavior.

Questions:

1. Should the CI job start the image built from the pull request? ADR-0007 R4 assumes so. This is ADR-0007 O1, which @example-architect needs to settle before the record can be accepted.
2. Why is token-gate to be supported without Kubernetes, and were other options weighed? The notes don't say, so the record gives no reason and lists no alternatives.

## Request 2

### File: docs/adr/0007-refuse-unsigned-and-hmac-tokens.md

````markdown
# Refuse tokens that use the algorithm `none` or an HMAC algorithm

## Status

Proposed

## Context

The `alg` member of a token's header names the algorithm that signed the token. The service verifies signatures with the
`jwx` library, which refuses a token whose `alg` is `none`. The library accepts `HS256`, `HS384`, and `HS512` when the
key set holds a symmetric key, and the service passes it every key that the JWKS of an issuer holds. Whether an
HMAC-signed token is accepted therefore depends on the keys that its issuer publishes.

## Decision

We will refuse every token whose header names the algorithm `none` or an HMAC algorithm, and we will give each of the two
cases its own reason code.

### Rules

#### Refused algorithms

- **R1** (`verify`, `server`). The service refuses a token whose header names the algorithm `none` with HTTP 401 and the
  reason code `TOKEN_ALG_NONE`.
- **R2** (`verify`, `server`). The service refuses a token whose header names the algorithm `HS256`, `HS384`, or `HS512`
  with HTTP 401 and the reason code `TOKEN_ALG_SYMMETRIC`. The refusal also applies where the JWKS of the token's issuer
  holds a symmetric key that verifies the signature, and after an upgrade from a version that accepted the token.

### Implementation notes

Adds no requirement. Check `alg` before the signature is verified, so that the result does not depend on the keys in the
JWKS or on how `jwx` reports a failure.

### Alternatives considered

- **A1. Accept HMAC with a shared secret per issuer.** The security review considered this option and rejected it. R2
  forbids it.

## Consequences

Negative:

- An issuer that signs with HMAC and publishes the symmetric key in its JWKS stops working on upgrade: the service
  accepted its tokens before and refuses them under R2. The issuer has to move to an asymmetric algorithm.
````

### Message to the user

I drafted ADR-0007 as `Proposed`. It has no open points, so you can set it to `Accepted` and add the acceptance date once the team signs off.

- **Algorithm `none` (ADR-0007 R1):** `jwx` already refuses these tokens during signature verification. The rule is still needed because it fixes the HTTP status and the reason code, and it holds even if the library changes.
- **HMAC (ADR-0007 R2):** This is a breaking change for some installations. Today the service accepts an HMAC-signed token if the issuer's JWKS holds the matching symmetric key. After the change, that token gets HTTP 401. The record lists this as a cost.
- **How the algorithm is determined:** I read "signed with `HS256`" as "the header names `HS256`". A token with an HMAC `alg` therefore gets `TOKEN_ALG_SYMMETRIC` even if its signature is also invalid.

Questions:

1. Why did the review reject HMAC with a shared secret per issuer? The notes give no reason, so ADR-0007 A1 gives none either. A common argument is that anyone who holds the secret to verify tokens can also issue them. If that was the reason, I will add it.
2. Do any issuers in use sign with HMAC today? They need to switch algorithms before the upgrade.

## Request 3

### File: docs/adr/0007-require-tls-1-2-for-outgoing-connections.md

````markdown
# Use TLS 1.2 or later for the outgoing connections of token-gate

## Status

Proposed

## Context

token-gate sets no minimum TLS version of its own. The client in Go's `crypto/tls` package refuses TLS 1.1 and older by
default, as the documentation of [`MinVersion` in `tls.Config`](https://pkg.go.dev/crypto/tls#Config) describes.

## Decision

We will use TLS 1.2 or later for every outgoing TLS connection of token-gate.

### Rules

#### Outgoing connections

- **R1** (`verify`, `server`). Every outgoing TLS connection of token-gate uses TLS 1.2 or later. Where the peer supports
  only TLS 1.1 or older, the handshake fails and token-gate sends no request over the connection.

### Implementation notes

Adds no requirement. A client that leaves `MinVersion` unset meets R1 through Go's default. A client that sets
`MinVersion` meets it with `tls.VersionTLS12` or later.

### Justification

Go's default alone does not settle the minimum version, because a client configuration with a lower `MinVersion`
overrides it. R1 rules out such a configuration.
````

### Message to the user

I drafted ADR-0007 as `Proposed`. It has no open points, so you can set it to `Accepted` and add the acceptance date once the team signs off.

- **No code change is needed today.** Go's default already meets ADR-0007 R1. The rule is still worth recording, because it stops a later change from lowering the minimum version for a connection.
- **Setting `MinVersion` explicitly is optional.** The notes don't ask for it, so the record leaves that choice to the implementer.
- **No check confirms the rule yet.** I suggest a test that connects token-gate's client to a server limited to TLS 1.1 and expects the handshake to fail. Once it exists, it can be listed under **Confirmation**, even if the record is already accepted.
- **Scope:** The rule covers outgoing connections of token-gate only. It does not cover incoming connections or `token-admin`.

Questions:

1. Do both `internal/verify` and `internal/server` open outgoing TLS connections? I couldn't check the code, so I tagged ADR-0007 R1 with both layers. If only one does, remove the other tag before the merge.
2. Did the review give a reason for choosing TLS 1.2 as the minimum, such as a compliance requirement, or consider requiring TLS 1.3? The notes mention neither, so the record doesn't either.
