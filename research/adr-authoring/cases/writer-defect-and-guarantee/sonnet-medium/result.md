## Request 1

### File: docs/adr/0007-support-token-gate-under-docker-without-kubernetes.md

````markdown
# Support token-gate under Docker without Kubernetes

## Status

Proposed

## Context

token-gate ships as a container image and a Helm chart. Some operators run it under Docker without Kubernetes, where the
chart does not apply.

Under Docker, operators need to trust a private CA for the HTTPS calls to the identity provider. The README of the
platform base image, `ghcr.io/example/platform-base`, documents how every image of the platform does this: the operator
mounts the certificate under `/tmp/cert`.

## Decision

We will support token-gate under Docker without Kubernetes, configured by environment variables and mounted files alone,
and we will check that support on every pull request with a Compose example.

### Rules

#### Running under Docker

- **R1** (`server`, `image`). token-gate runs under Docker without Kubernetes, and environment variables and mounted
  files alone can supply every setting it needs.

#### Compose example

- **R2** (`docker`). `deploy/docker/` holds a Compose example that runs token-gate.
- **R3** (`ci`). On every pull request, a CI job starts the Compose example in `deploy/docker/` and calls `GET /ready`.
  The job fails if the call does not return a success status.

### Implementation notes

Adds no requirement. Build the image in the CI job from the code of the pull request, so that the job tests the change
and not a published release. Retry `GET /ready` with a timeout while the container starts.

## Consequences

Negative:

- Docker is a second supported way to run token-gate, so a change cannot rely on Kubernetes to supply a setting (R1).
- Every pull request spends CI time starting the Compose example (R3).
````

### Message to the user

I wrote ADR-0007 as `Proposed`. If the architect's decision counts as acceptance, give me the date and I will set `Accepted`.

**The entrypoint question is a bug, so the record has no rule or open point for it.** The base image's README and the platform's guide for service images already settle it: keep `/usr/bin/entrypoint.sh` and set the service's binary as `CMD`. `build/token-gate/Dockerfile` departs from that with no recorded reason, and `build/token-admin/Dockerfile` follows it. Until this is fixed, mounting a private CA under `/tmp/cert` has no effect on token-gate.

Proposed issue:

- **Type:** Bug
- **Title:** token-gate image replaces the platform entrypoint, so certificates under `/tmp/cert` are not trusted
- **Contract:** the README of `ghcr.io/example/platform-base` and the platform's guide for service images
- **Fix:**
  - In `build/token-gate/Dockerfile`, remove the `ENTRYPOINT` line and set `CMD ["/usr/local/bin/token-gate"]`.
  - In the chart, add `emptyDir` volumes at `/etc/ssl/certs` and `/usr/local/share/ca-certificates`, because the root file system is read-only.
  - Check that the chart does not set `command`, which would bypass the entrypoint.
  - Check that public CAs are still trusted with the volumes in place, because an `emptyDir` hides what the image holds at that path.

If someone knows a reason for the current `ENTRYPOINT`, tell me, and I will revisit this.

I read "calls `GET /ready`" as requiring a success status (ADR-0007 R3). I could not see ADR-0001 to ADR-0006, so I have not checked them for conflicting rules.

## Request 2

### File: docs/adr/0007-refuse-unsigned-and-hmac-signed-tokens.md

````markdown
# Refuse unsigned tokens and HMAC-signed tokens

## Status

Proposed

## Context

`internal/verify` verifies token signatures with the `jwx` library and passes it every key that the JWKS of an issuer
holds. `jwx` refuses a token whose `alg` is `none` when it verifies a signature. It accepts `HS256`, `HS384`, and `HS512`
when the key set holds a symmetric key.

## Decision

We will refuse tokens that are unsigned or signed with HMAC, each with HTTP 401 and a reason code that names the cause.

### Rules

#### Token algorithms

- **R1** (`verify`, `server`). A token whose header has the `alg` value `none` is refused with HTTP 401 and the reason
  code `TOKEN_ALG_NONE`.
- **R2** (`verify`, `server`). A token whose header has the `alg` value `HS256`, `HS384`, or `HS512` is refused with
  HTTP 401 and the reason code `TOKEN_ALG_SYMMETRIC`, whatever keys the JWKS of its issuer holds.

### Implementation notes

Adds no requirement. Check `alg` in the token header before calling `jwx`, so that token-gate chooses the reason code.
Test R2 with a JWKS that holds the matching symmetric key and a token with a valid signature.

### Alternatives considered

- **A1. Accept HMAC with a shared secret per issuer.** The security review rejected this option (R2).

## Consequences

Negative:

- An issuer that signs with `HS256`, `HS384`, or `HS512` stops working on upgrade: its tokens are refused, including
  those that verify against a symmetric key in its JWKS (R2).
````

### Message to the user

I wrote ADR-0007 as `Proposed`. If the security architect's decision counts as acceptance, give me the date and I will set `Accepted`.

- **Publication timing:** ADRs are public, and this one shows that token-gate accepts HMAC tokens when an issuer's JWKS holds a symmetric key. Anyone who can read that key can forge tokens, so consider merging the record together with the fix for ADR-0007 R2, or after it.
- **Reason for rejecting HMAC:** the notes give none, so ADR-0007 A1 only records the rejection. What was the reason? Adding it before acceptance will help whoever reopens the question.
- **Affected issuers:** do any issuers in use sign with HMAC? If so, their operators need notice before the upgrade.
- **Not checked:** I could not see ADR-0001 to ADR-0006. Check them for rules on 401 responses or reason codes, especially one that would give a different code to a token that is both expired and HMAC-signed.

## Request 3

### File: docs/adr/0007-require-tls-1-2-or-later-for-outgoing-connections.md

````markdown
# Require TLS 1.2 or later for the outgoing connections of token-gate

## Status

Proposed

## Context

token-gate opens its TLS connections with Go's `crypto/tls` client and sets no minimum version of its own.

### Premises

- **P1** (R1). By default, a `crypto/tls` client refuses TLS 1.1 and older (documentation of
  [`tls.Config.MinVersion`](https://pkg.go.dev/crypto/tls#Config)). If a Go release lowers this default, a connection
  that relies on it can use a version that R1 forbids.

## Decision

We will use TLS 1.2 or later for every outgoing TLS connection of token-gate.

### Rules

#### Outgoing TLS

- **R1** (`verify`, `server`). Every TLS connection that token-gate opens as a client uses TLS 1.2 or later. The
  handshake fails if the peer offers only TLS 1.1 or older.

### Implementation notes

Adds no requirement. A test that connects token-gate's outgoing client to a local server limited to TLS 1.1, and expects
the handshake to fail, checks both R1 and P1 on the Go version that builds token-gate.

## Consequences

Negative:

- token-gate cannot connect to an identity provider or other peer that offers only TLS 1.1 or older (R1).
````

### Message to the user

I wrote ADR-0007 as `Proposed`. If the security architect's decision counts as acceptance, give me the date and I will set `Accepted`.

- **Rule despite the Go default:** the security review chose this minimum, so it is recorded as ADR-0007 R1. Because token-gate relies on Go for it, ADR-0007 P1 records that dependency.
- **No check yet:** the test described under the implementation notes would catch a lowered default. You can add it to **Confirmation** once it exists.
- **Explicit minimum:** did the review consider setting `MinVersion` in token-gate? The notes do not show that it was weighed, so I did not list it as an alternative.
- **Not checked:** I tagged ADR-0007 R1 `verify` and `server` without seeing the code. Add the layer of any other code that opens TLS connections. I also could not check ADR-0001 to ADR-0006 for conflicting rules.
