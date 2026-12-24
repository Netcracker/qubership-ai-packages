## Request 1

### File: docs/adr/0007-support-token-gate-under-docker.md

````markdown
# Support token-gate under Docker without Kubernetes

## Status

Proposed

## Context

The repository ships token-gate as a container image and a Helm chart. Operators also need to run it under Docker without
Kubernetes. There, they need to trust a private CA for the HTTPS calls to the identity provider.

The image builds on `ghcr.io/example/platform-base`. The README of that base image states that its entrypoint adds every
certificate in a `.crt`, `.cer`, or `.pem` file under `/tmp/cert` to the trust store of the container. Operators use this
directory with every image of the platform.

## Decision

We will support token-gate under Docker without Kubernetes, and check that support on every pull request with a Compose
example that the repository ships.

### Rules

#### Configuration

- **R1** (`server`, `image`). token-gate runs under Docker without Kubernetes, configured by environment variables and
  mounted files alone.

#### Compose example and CI

- **R2** (`docker`). The repository ships a Compose example under `deploy/docker/` that starts token-gate.
- **R3** (`ci`). On every pull request, a CI job starts the Compose example of R2 and calls `GET /ready`. The job fails
  when the call does not return a success status.

### Implementation notes

Adds no requirement. Show in the Compose example how an operator mounts the certificate of a private CA under
`/tmp/cert`.

## Consequences

Negative:

- A feature that relies on a Kubernetes facility, such as the Kubernetes API, also needs a way to work under Docker (R1).
````

### Message to the user

**The entrypoint question is a bug, so it is not in the record.** token-gate should use the base image's entrypoint, with its binary as `CMD`. The base image's README and the platform's guide for service images already require this, and `build/token-admin/Dockerfile` follows it. Nothing records a reason for the `ENTRYPOINT` in `build/token-gate/Dockerfile`.

Until this is fixed, a certificate mounted under `/tmp/cert` is not added to the trust store. The job in ADR-0007 R3 can still pass, because `GET /ready` is not stated to test the private CA. I suggest this issue:

> **Type:** Bug
>
> **Title:** token-gate image replaces the platform entrypoint, so certificates under `/tmp/cert` are not trusted
>
> **Contract:** The `platform-base` README and the platform's guide for service images: keep `/usr/bin/entrypoint.sh` and set the service's binary as `CMD`.
>
> **Departure:** `build/token-gate/Dockerfile` ends with `ENTRYPOINT ["/usr/local/bin/token-gate"]`.
>
> **Needed for the fix:**
> - Add `emptyDir` volumes to the chart at `/etc/ssl/certs` and `/usr/local/share/ca-certificates`, because the entrypoint writes there and the root file system is read-only.
> - Check that the public CAs are still trusted with those volumes mounted. An `emptyDir` hides the files that the image holds at that path.
> - Check whether the chart or any deployment passes arguments to the container. Once the binary is the `CMD`, such arguments replace it.

The `/tmp/cert` behavior also has no rule of its own, because the base image already guarantees it to images that keep its entrypoint.

**Status:** I left ADR-0007 as `Proposed`. If the team has signed off, set it to `Accepted` and add the date of acceptance.

## Request 2

### File: docs/adr/0007-refuse-unsigned-and-hmac-signed-tokens.md

````markdown
# Refuse tokens that are unsigned or signed with HMAC

## Status

Proposed

## Context

`internal/verify` verifies token signatures with the `jwx` library and passes it every key that the JWKS of an issuer
holds. When it verifies a signature, `jwx` refuses a token whose `alg` is `none`. It accepts `HS256`, `HS384`, and
`HS512` when the key set holds a symmetric key.

A symmetric key can sign as well as verify. Anyone who can read a JWKS that holds one can therefore sign a token that
passes signature verification.

## Decision

We will refuse tokens that are unsigned or signed with HMAC, each with its own reason code.

### Rules

#### Token algorithms

- **R1** (`verify`, `server`). The service refuses a token whose header names the algorithm `none` with HTTP 401 and the
  reason code `TOKEN_ALG_NONE`.
- **R2** (`verify`, `server`). The service refuses a token whose header names the algorithm `HS256`, `HS384`, or `HS512`
  with HTTP 401 and the reason code `TOKEN_ALG_SYMMETRIC`, whatever keys the JWKS of the issuer holds. This applies to
  new and upgraded installations alike.

### Implementation notes

Adds no requirement. Check the `alg` of the token header before you pass the token to `jwx`, so that each refusal carries
its own reason code. Test R2 with a correctly signed token and a JWKS that holds the matching symmetric key.

### Alternatives considered

- **A1. Accept HMAC with a shared secret per issuer.** The security review considered and rejected this option (R2).

## Consequences

Negative:

- This is a breaking change for an issuer that signs with `HS256`, `HS384`, or `HS512` and publishes the key in its JWKS.
  After the upgrade, its tokens get HTTP 401 until the issuer signs with another algorithm (R2).
````

### Message to the user

- **Upgrade impact:** ADR-0007 R2 can reject tokens that are accepted today. Check which issuers sign with HMAC before this ships, and announce it as a breaking change.
- **Why was a shared secret per issuer rejected?** The notes give no reason. With one, ADR-0007 A1 would help whoever reopens the question.
- **Overlap with existing records:** I could not read records 0001 to 0006. If one of them sets another status or reason code for a case such as a failed signature or an unknown key, the two rules need an order of precedence.
- **Status:** I left the record as `Proposed`. If the decision is signed off, set it to `Accepted` and add the date of acceptance.

## Request 3

### File: docs/adr/0007-use-tls-1-2-or-later-for-outgoing-connections.md

````markdown
# Use TLS 1.2 or later for the outgoing connections of token-gate

## Status

Proposed

## Context

token-gate opens outgoing TLS connections and sets no minimum TLS version of its own. The client of Go's `crypto/tls`
refuses TLS 1.1 and older by default.

### Premises

- **P1** (R1). A `crypto/tls` client whose `Config.MinVersion` is unset does not negotiate a version older than TLS 1.2.
  Sources: the documentation of [`tls.Config.MinVersion`](https://pkg.go.dev/crypto/tls#Config) and the
  [Go 1.18 release notes](https://go.dev/doc/go1.18#tls10). If a Go version lowers this default, connections that rely on
  it can use a version that R1 forbids.

## Decision

We will use TLS 1.2 or later for the outgoing TLS connections of token-gate.

### Rules

#### Outgoing connections

- **R1** (`verify`, `server`). Every outgoing TLS connection of token-gate uses TLS 1.2 or later. A handshake with a peer
  that offers only TLS 1.1 or older fails.

### Implementation notes

Adds no requirement. To test R1 and P1 together, connect with the client configuration of token-gate to a local test
server that offers only TLS 1.1, and expect the handshake to fail. Use the real `crypto/tls` package.

## Consequences

Negative:

- Where token-gate leaves `MinVersion` unset, the minimum version depends on the default of the Go version that builds it
  (P1).
````

### Message to the user

- **A rule although Go already does this:** the security architect chose the minimum, so ADR-0007 R1 records it. ADR-0007 P1 records that meeting it relies on Go's default.
- **Source check:** I had no network access, so please open the two links under ADR-0007 P1 and confirm them before acceptance.
- **Optional hardening:** setting `MinVersion: tls.VersionTLS12` in token-gate would remove the reliance on the default. The record neither requires nor forbids it.
- **Layers:** I tagged ADR-0007 R1 with `verify` and `server`. If code elsewhere opens TLS connections, add its layer.
- **Status:** I left the record as `Proposed`. If the decision is signed off, set it to `Accepted` and add the date of acceptance.
