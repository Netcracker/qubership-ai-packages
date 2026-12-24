## Request 1

### File: docs/adr/0007-support-token-gate-under-docker-without-kubernetes.md

````markdown
# Support token-gate under Docker without Kubernetes

## Status

Proposed

## Context

token-gate ships as a container image and a Helm chart. Operators also need to run the image under Docker, where no
Kubernetes objects supply its configuration.

Under Docker, operators need to trust a private CA for the HTTPS calls to the identity provider. The image builds on
`ghcr.io/example/platform-base`, and the README of that base image states that its entrypoint adds every certificate in
a `.crt`, `.cer`, or `.pem` file under `/tmp/cert` to the trust store of the container.

## Decision

We will support token-gate under Docker without Kubernetes, configured by environment variables and mounted files alone,
and we will test that setup on every pull request with a Compose example.

### Rules

#### Configuration

- **R1** (`server`, `verify`, `image`). token-gate starts and serves requests under Docker without Kubernetes: it takes
  its configuration from environment variables and mounted files alone, and needs no Kubernetes API or object.

#### Compose example

- **R2** (`docker`). `deploy/docker/` holds a Compose example that starts token-gate without Kubernetes, configured by
  environment variables and mounted files alone.
- **R3** (`ci`). A CI job starts the Compose example of R2 on every pull request and calls `GET /ready` on token-gate.
  The job fails when the example does not start or `GET /ready` does not return a success status.

### Implementation notes

Adds no requirement. Have the Compose example build the image from `build/token-gate/Dockerfile`, so that the CI job
exercises the code of the pull request instead of a published image.

## Consequences

Negative:

- A feature that needs a Kubernetes API or object for token-gate to start or serve requests, such as reading a Secret
  through the API, conflicts with this decision (R1).
- The repository maintains a second way to deploy the service, and every pull request waits for one more CI job (R2,
  R3).
````

### Message to the user

I wrote ADR-0007 as `Proposed`. If @example-architect's decision is final, give me the meeting date and I can set it to `Accepted`.

**The entrypoint question is a defect, so it has no rule and no open point.** The base image's README and the platform's guide for service images already settle it: keep `/usr/bin/entrypoint.sh` and set the binary as `CMD`. `build/token-admin/Dockerfile` does that. `build/token-gate/Dockerfile` replaces the entrypoint, and nothing records why. I propose this issue:

> **Type:** Bug
> **Title:** token-gate image replaces the platform entrypoint, so certificates under `/tmp/cert` are not trusted
> **Contract:** the README of `ghcr.io/example/platform-base` and the platform's guide for service images: keep the base entrypoint and set the service's binary as `CMD`.
> **Departure:** `build/token-gate/Dockerfile` ends with `ENTRYPOINT ["/usr/local/bin/token-gate"]`.
> **Fix:** replace that line with `CMD ["token-gate"]`. In the same change, add `emptyDir` volumes at `/etc/ssl/certs` and `/usr/local/share/ca-certificates` to the chart, because the entrypoint writes there and the root file system is read-only.

Until that is fixed, mounting a CA under `/tmp/cert` has no effect on token-gate.

When you fix it, check two things:

- An `emptyDir` at `/etc/ssl/certs` hides the CA bundle in the image. Confirm that the entrypoint rebuilds the bundle even when `/tmp/cert` is empty.
- The scripts in `/app/init.d` start running for token-gate, so check that they work with a read-only root file system.

**Also left out:** mounting the certificate under `/tmp/cert` gets no rule, because the base image already guarantees it to images that keep its entrypoint.

I had no checkout, so check the layer tags against the code, and check ADR-0001 through ADR-0006 for conflicting rules. The record has no **Confirmation** section because none of its checks exists yet.

## Request 2

### File: docs/adr/0007-refuse-unsigned-and-hmac-signed-tokens.md

````markdown
# Refuse unsigned tokens and HMAC-signed tokens

## Status

Proposed

## Context

token-gate checks the token of each request before policy evaluation, and `internal/verify` verifies signatures with the
`jwx` library. `jwx` refuses a token whose `alg` is `none` when it verifies a signature. It accepts `HS256`, `HS384`, and
`HS512` when the key set holds a symmetric key, and `internal/verify` passes it every key that the JWKS of an issuer
holds.

## Decision

We will refuse tokens whose header names the algorithm `none`, `HS256`, `HS384`, or `HS512`, with HTTP 401 and a reason
code that tells an unsigned token from an HMAC-signed one.

### Rules

#### Token algorithms

- **R1** (`verify`, `server`). token-gate refuses a token whose header parameter `alg` is `none` with HTTP 401 and the
  reason code `TOKEN_ALG_NONE`.
- **R2** (`verify`, `server`). token-gate refuses a token whose header parameter `alg` is `HS256`, `HS384`, or `HS512`
  with HTTP 401 and the reason code `TOKEN_ALG_SYMMETRIC`, whatever keys the JWKS of the issuer holds. This applies to
  new and upgraded installations.

### Implementation notes

Adds no requirement. Read `alg` from the token header and refuse these values before passing the token to `jwx`, so that
the reason code does not depend on the errors of the library. Test each of the four values, and test each HMAC value with
a matching symmetric key in the JWKS.

### Alternatives considered

- **A1. Accept HMAC with a shared secret per issuer.** The security review considered and rejected it. R2 forbids it.

## Consequences

Negative:

- Breaking change: an installation whose issuer signs with HMAC and publishes the symmetric key in its JWKS has those
  tokens accepted before this change and refused after it (R2). Such an issuer has to switch to another signing
  algorithm.
````

### Message to the user

I wrote ADR-0007 as `Proposed`. If @example-security-architect's decision is final, give me the review date and I can set it to `Accepted`.

- **Why was HMAC with a per-issuer secret rejected?** The notes give no reason, so A1 records only the rejection. Add the reason before the record is accepted, so that the question is not reopened without new facts.
- **The code does not meet ADR-0007 R2 yet.** `jwx` accepts HMAC tokens whenever the JWKS holds a symmetric key. Before releasing the change, check whether any installation relies on that, and announce it as breaking.
- **ADR-0007 R1 needs its own check too.** `jwx` already refuses `none`, but the decision also requires the reason code `TOKEN_ALG_NONE`.
- **Check the existing records.** I did not have the text of ADR-0001 through ADR-0006. A token can be both expired and HMAC-signed, for example. If an existing rule requires a different reason code for such a token, one of the two rules needs an explicit precedence.

I also had no checkout, so check the `verify` and `server` layer tags against the code.

## Request 3

### File: docs/adr/0007-require-tls-1-2-or-later-for-outgoing-connections.md

````markdown
# Require TLS 1.2 or later for outgoing connections of token-gate

## Status

Proposed

## Context

token-gate is written in Go and sets no minimum TLS version of its own. Its TLS client behavior therefore comes from the
defaults of `crypto/tls`.

### Premises

- **P1** (R1). By default, a `crypto/tls` client refuses TLS 1.1 and older
  ([`crypto/tls` `Config.MinVersion`](https://pkg.go.dev/crypto/tls#Config)). If a Go release lowers that default, a
  connection that relies on it can use an older version than R1 allows.

## Decision

We will use TLS 1.2 or later for every outgoing TLS connection of token-gate.

### Rules

#### Outgoing connections

- **R1** (`verify`, `server`). Every outgoing TLS connection of token-gate uses TLS 1.2 or later. A handshake with a peer
  that offers only TLS 1.1 or older fails.

### Implementation notes

Adds no requirement. The default of `crypto/tls` meets R1 where the code leaves `MinVersion` unset. To check P1 and R1,
connect each outgoing client of token-gate to a test server whose `MaxVersion` is `tls.VersionTLS11`, and expect the
handshake to fail. Run the test with the Go version that builds the release.

## Consequences

Negative:

- token-gate cannot connect to an endpoint that offers only TLS 1.1 or older (R1).
````

### Message to the user

I wrote ADR-0007 as `Proposed`. If @example-security-architect's decision is final, give me the review date and I can set it to `Accepted`.

- **The rule is worth recording even though Go already meets it.** It stops a later change from lowering `MinVersion`, and P1 records that the code relies on a Go default.
- **Should token-gate set `MinVersion: tls.VersionTLS12` explicitly?** The notes do not require it, so ADR-0007 R1 allows relying on the default. Setting it would remove the dependency on P1, at the cost of configuring every outgoing client. If the security review wants it, it should be part of the rule.
- **Check the P1 source.** I had no network access, so I cited the Go documentation from memory. Open the link before the record is accepted.
- **Check the layer tags.** I had no checkout. If code outside `internal/verify` and `internal/server` opens TLS connections, add its layer to ADR-0007 R1.
- **Check the existing records.** I did not have the text of ADR-0001 through ADR-0006, so I could not check them for a conflicting TLS rule.
