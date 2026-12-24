## Request 1

### File: docs/adr/0007-docker-without-kubernetes.md

````markdown
# Support token-gate under Docker without Kubernetes

## Status

Proposed

## Context

token-gate ships as a container image and a Helm chart. The chart covers Kubernetes only.

Operators who run token-gate under Docker need it to trust a private CA for the HTTPS calls to the identity provider.
The README of the platform base image, `ghcr.io/example/platform-base`, defines how a container receives such a CA: the
operator mounts its certificate under `/tmp/cert`.

## Decision

We will support token-gate under Docker without Kubernetes, configured by environment variables and mounted files alone.
We will keep a Compose example of that setup in the repository and start it in CI on every pull request.

### Rules

#### Configuration

- **R1** (`image`, `server`, `verify`). Under Docker without Kubernetes, a token-gate container starts and serves
  requests with environment variables and mounted files as its only configuration. No setting that it needs there
  requires a command-line argument, the Kubernetes API, or a rebuilt image.

#### Compose example

- **R2** (`docker`). `deploy/docker/` holds a Compose example that starts token-gate without Kubernetes and configures
  it by environment variables and mounted files alone.
- **R3** (`ci`). On every pull request, a CI job starts the Compose example in `deploy/docker/` and calls `GET /ready`
  on token-gate. The job fails unless the call returns a successful (2xx) status.

### Implementation notes

Adds no requirement. Build the token-gate image from the pull request in the CI job and start the Compose example with
that image. A published image would not show whether the pull request breaks the Docker setup.
````

### Message to the user

I drafted `docs/adr/0007-docker-without-kubernetes.md` with the status `Proposed`. It covers the configuration of token-gate under Docker (ADR-0007 R1), the Compose example (ADR-0007 R2), and the CI job (ADR-0007 R3). It has no open points. The notes don't say what `GET /ready` must return, so ADR-0007 R3 requires a 2xx status.

**The entrypoint question is already settled, so I left it out of the record.** The platform's guide for service images says to keep the base entrypoint and set the service's binary as `CMD`. `build/token-gate/Dockerfile` departs from that with no recorded reason, while `build/token-admin/Dockerfile` follows it. This is a bug to fix rather than a decision to record. I suggest this issue:

> **Type:** Bug
>
> **Title:** token-gate image bypasses the platform entrypoint, so certificates under `/tmp/cert` are ignored
>
> **Contract:** The platform's guide for service images says to keep the entrypoint of the base image and to set the service's binary as `CMD`. The README of the base image says that `/usr/bin/entrypoint.sh` adds the certificates under `/tmp/cert` to the trust store, runs the scripts in `/app/init.d`, and then runs its arguments.
>
> **Departure:** `build/token-gate/Dockerfile` ends with `ENTRYPOINT ["/usr/local/bin/token-gate"]`, which replaces the platform entrypoint. Neither the certificates nor the init scripts are processed.
>
> **Fix:**
> - In `build/token-gate/Dockerfile`, remove the `ENTRYPOINT` line and set the binary as `CMD`.
> - In the chart, mount `emptyDir` volumes at `/etc/ssl/certs` and `/usr/local/share/ca-certificates`. The entrypoint writes there, and the root file system of the Pod is read-only.
>
> Release the image and chart changes together.

The `emptyDir` volumes are only needed for this fix, so they belong in the issue too. Until it is fixed, a private CA mounted under `/tmp/cert` has no effect on token-gate, under Docker or Kubernetes.

Two questions:

- Shall I open this issue?
- Why did the team decide to support Docker without Kubernetes? The notes give no reason, so the record has no **Justification**. If you tell me, I'll add it.

## Request 2

### File: docs/adr/0007-refuse-unsigned-and-hmac-tokens.md

````markdown
# Refuse tokens that are unsigned or signed with HMAC

## Status

Proposed

## Context

The `alg` header of a token names the algorithm of its signature. The value `none` marks a token without a signature,
and `HS256`, `HS384`, and `HS512` are the HMAC algorithms, which sign and verify with the same symmetric key.

`internal/verify` verifies signatures with the `jwx` library. When it verifies a signature, `jwx` refuses a token whose
`alg` is `none`, but it accepts the three HMAC algorithms when the key set holds a symmetric key. When this record was
written, `internal/verify` passed `jwx` every key that the JWKS of an issuer held, so an issuer that published a
symmetric key could have its HMAC tokens accepted.

## Decision

We will refuse every token whose header names the algorithm `none` or an HMAC algorithm, and give each of the two cases
its own reason code.

### Rules

#### Refused algorithms

- **R1** (`verify`, `server`). token-gate refuses a request whose token has the `alg` header `none` with HTTP 401 and
  the reason code `TOKEN_ALG_NONE`.
- **R2** (`verify`, `server`). token-gate refuses a request whose token has the `alg` header `HS256`, `HS384`, or
  `HS512` with HTTP 401 and the reason code `TOKEN_ALG_SYMMETRIC`, whether or not the signature is valid and whether or
  not a symmetric key is available for the issuer.

### Implementation notes

Adds no requirement. Read `alg` from the token header and compare it with the refused values before passing the token to
`jwx`. The check then selects the reason code without interpreting an error of the library, and the result does not
depend on the keys in the JWKS.

### Alternatives considered

- **A1. Accept HMAC tokens with a shared secret per issuer.** Rejected by R2, which refuses an HMAC token also where
  token-gate could hold a secret for its issuer.

## Consequences

Negative:

- Clients of an issuer that signs with HMAC and publishes the symmetric key in its JWKS get HTTP 401 after the upgrade,
  where token-gate accepted their tokens before (R2). The issuer has to move to an asymmetric algorithm.
````

### Message to the user

I drafted `docs/adr/0007-refuse-unsigned-and-hmac-tokens.md` with the status `Proposed`. It has no open points.

- **`none` (ADR-0007 R1):** `jwx` already refuses these tokens when it verifies a signature. I still wrote the rule because the refusal and its reason code are your team's decision and should not depend on the library.
- **HMAC (ADR-0007 R2):** this changes behavior. token-gate can accept these tokens today if the issuer's JWKS holds a symmetric key. The notes say "signed with", and I wrote the rule against the `alg` header, so a token that names an HMAC algorithm gets `TOKEN_ALG_SYMMETRIC` even if its signature is invalid.

Two questions:

- Why did the review reject HMAC with a shared secret per issuer? The notes give no reason, so ADR-0007 A1 only points to the rule that excludes it. One possible reason is that anyone who holds the secret to verify tokens can also sign them. If that was the reason, I'll add it.
- Does any issuer in use sign with HMAC? Its clients will get HTTP 401 after the upgrade, so it needs to switch algorithms first.

## Request 3

### File: docs/adr/0007-outgoing-tls-1-2-or-later.md

````markdown
# Use TLS 1.2 or later for the outgoing connections of token-gate

## Status

Proposed

## Context

The `crypto/tls` client of Go refuses TLS 1.1 and older by default, as the documentation of
[`Config.MinVersion`](https://pkg.go.dev/crypto/tls#Config) describes. When this record was written, token-gate set no
minimum version of its own.

## Decision

We will use TLS 1.2 or later for every outgoing TLS connection of token-gate.

### Rules

#### Outgoing connections

- **R1** (`verify`, `server`). Every outgoing TLS connection of token-gate uses TLS 1.2 or later. Where the remote
  server supports only TLS 1.1 or older, the handshake fails and token-gate sends no request over that connection.

### Implementation notes

Adds no requirement. Both the default of `crypto/tls` and an explicit `MinVersion` of `tls.VersionTLS12` or later meet
R1. To test the refusal, connect the HTTP client that token-gate uses to a test server whose `MaxVersion` is
`tls.VersionTLS11`, and expect the handshake to fail.
````

### Message to the user

I drafted `docs/adr/0007-outgoing-tls-1-2-or-later.md` with the status `Proposed`. It has one rule, ADR-0007 R1, and no open points.

- **Why it is a rule:** Go's default already provides this minimum, but the security architect chose it for token-gate. The rule also applies to any later change that sets its own TLS configuration.
- **No code change needed:** token-gate meets the rule through Go's default. I recorded the missing minimum version as a fact, not a requirement, so setting `MinVersion` explicitly to TLS 1.2 or later is also allowed.
- **No check yet:** I know of no test for this, so the record has no **Confirmation** section. The implementation notes describe a test that would catch a lower minimum. Once it exists, it can be added to the record, even after acceptance.

Do you want me to write that test?
