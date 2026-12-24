## Request 1

### File: docs/adr/0007-docker-without-kubernetes.md

````markdown
# Support token-gate under Docker without Kubernetes

## Status

Proposed

## Context

The repository ships token-gate as a container image and a Helm chart, so its only packaged installation needs
Kubernetes. Some operators run the image under Docker alone.

Those operators may need to trust a private CA for the HTTPS calls to the identity provider. The README of the platform
base image, `ghcr.io/example/platform-base`, already defines how a container does that: the operator mounts the
certificate under `/tmp/cert`. This record therefore decides nothing about CA certificates.

## Decision

We will support token-gate under Docker without Kubernetes, configured by environment variables and mounted files alone,
and keep a Compose example that CI starts on every pull request.

### Rules

#### Running under Docker

- **R1** (`image`, `server`, `verify`). token-gate starts and serves requests in a Docker container that has no access
  to a Kubernetes API.
- **R2** (`image`, `server`, `verify`). An operator can set every setting of token-gate through an environment variable
  or a mounted file. No setting requires another source, such as a command-line argument or the Kubernetes API.

#### The Compose example

- **R3** (`docker`). `deploy/docker/` holds a Compose example that starts token-gate and configures it through
  environment variables and mounted files alone.
- **R4** (`ci`). On every pull request, a CI job starts the Compose example in `deploy/docker/` with the token-gate image
  built from that pull request and calls `GET /ready`. The job fails when token-gate does not start or when `GET /ready`
  does not return a 2xx status.

## Consequences

Negative:

- Every pull request pays for an image build and a container start, including one that changes only the chart (R4). In
  return, a change that breaks token-gate under Docker is found before it merges.

## Open points

- **O1.** Which image does the CI job start? R4 assumes the image built from the pull request, because a published image
  would not show whether the pull request breaks token-gate under Docker. The other answer is the latest published
  image. @example-architect decides. Affects R4.
````

### Message to the user

I drafted `docs/adr/0007-docker-without-kubernetes.md` as `Proposed`. It covers Docker support, configuration, the Compose example, and the CI job.

**Left out: the entrypoint question and the chart volumes.** The platform already settles the entrypoint. The base image's README and the platform's guide for service images say to keep `/usr/bin/entrypoint.sh` and set the binary as `CMD`. `build/token-admin/Dockerfile` does that. `build/token-gate/Dockerfile` replaces the entrypoint, and no comment, record, or issue says why. That makes it a bug to fix, not a decision to record. The `emptyDir` volumes only make the fix work, so they belong in the same issue.

I suggest opening this issue:

> **Type:** Bug
>
> **Title:** token-gate image bypasses the platform entrypoint, so certificates in `/tmp/cert` are ignored
>
> `build/token-gate/Dockerfile` ends with `ENTRYPOINT ["/usr/local/bin/token-gate"]`, which replaces the entrypoint of `ghcr.io/example/platform-base`. As a result, certificates under `/tmp/cert` are not added to the trust store, and scripts in `/app/init.d` do not run. The base image's README and the platform's guide for service images require the base entrypoint, with the service's binary as `CMD`.
>
> **Fix:**
> - In `build/token-gate/Dockerfile`, replace the `ENTRYPOINT` line with `CMD ["/usr/local/bin/token-gate"]`.
> - In the chart, mount `emptyDir` volumes at `/etc/ssl/certs` and `/usr/local/share/ca-certificates`. The entrypoint writes there, and the root file system is read-only.
> - Check that the Pod starts, that a private CA mounted under `/tmp/cert` is trusted, and that public CAs are still trusted, because the empty volume at `/etc/ssl/certs` hides the image's own files.

Until this is fixed, operators cannot use `/tmp/cert` with token-gate, under Docker or Kubernetes.

**Question for @example-architect:** should the CI job start the image built from the pull request? I assumed so in ADR-0007 R4. ADR-0007 O1 asks for confirmation, and it blocks `Accepted` until it is answered.

I had no access to the code, so I have not checked whether every setting already meets ADR-0007 R2. Please also check the layer tags on ADR-0007 R1 and ADR-0007 R2.

## Request 2

### File: docs/adr/0007-refuse-unsigned-and-hmac-tokens.md

````markdown
# Refuse unsigned tokens and tokens signed with HMAC

## Status

Proposed

## Context

`internal/verify` verifies signatures with the `jwx` library and passes it every key that the JWKS of an issuer holds.
When `jwx` verifies a signature, it refuses a token whose `alg` is `none`. It accepts `HS256`, `HS384`, and `HS512` when
the key set holds a symmetric key. An issuer that puts a symmetric key in its JWKS therefore makes token-gate accept HMAC
tokens, although nobody chose that for token-gate.

## Decision

We will refuse every token whose header names the algorithm `none` or an HMAC algorithm, each with its own reason code.

### Rules

#### Refused algorithms

- **R1** (`verify`, `server`). token-gate refuses a token whose `alg` header is `none` with HTTP 401 and the reason code
  `TOKEN_ALG_NONE`.
- **R2** (`verify`, `server`). token-gate refuses a token whose `alg` header is `HS256`, `HS384`, or `HS512` with HTTP
  401 and the reason code `TOKEN_ALG_SYMMETRIC`. This includes a token whose signature a symmetric key in the JWKS of its
  issuer verifies, and a token that an existing installation accepted before its upgrade.

### Implementation notes

Adds no requirement. Check the `alg` header before looking up a key or calling `jwx`. Otherwise, a missing key or a
failed signature check can produce another reason code first.

### Alternatives considered

- **A1. Accept HMAC with a shared secret per issuer.** Rejected by R2. An HMAC key both signs and verifies, so every
  holder of the shared secret, token-gate included, could issue tokens in the name of the issuer.

## Consequences

Negative:

- After an upgrade, an installation whose issuer signs with `HS256`, `HS384`, or `HS512` gets HTTP 401 for tokens that
  token-gate accepted before (R2). The issuer has to move to an asymmetric algorithm before the upgrade.
````

### Message to the user

I drafted `docs/adr/0007-refuse-unsigned-and-hmac-tokens.md` as `Proposed`. Both refusals are in one record because one authority settled them together.

- **`none`:** `jwx` already refuses these tokens. I still wrote ADR-0007 R1 because the review chose the refusal, its status, and its reason code for this service.
- **HMAC is a breaking change:** token-gate accepts an HMAC token today if the issuer's JWKS holds a matching symmetric key. ADR-0007 R2 ends that on upgrade, so it belongs in the release notes.
- **"Signed with" means the `alg` header:** a token that names `HS256` gets `TOKEN_ALG_SYMMETRIC` even if its signature is invalid.

Questions for @example-security-architect:

1. Why was HMAC with a shared secret per issuer rejected? The notes give no reason. ADR-0007 A1 gives mine: anyone who holds the secret can also issue tokens. Please confirm or correct it.
2. Has the team signed off on the record? If so, give me the acceptance date, and I will set it to `Accepted`.

## Request 3

### File: docs/adr/0007-outgoing-tls-minimum-version.md

````markdown
# Use TLS 1.2 or later for outgoing connections

## Status

Proposed

## Context

token-gate opens its outgoing TLS connections with the client of Go's `crypto/tls` and sets no minimum version of its
own.

### Premises

- **P1** (R1). Where the configuration sets no minimum version, the client of Go's `crypto/tls` refuses TLS 1.1 and
  older. Source: the documentation of [`MinVersion` in `tls.Config`](https://pkg.go.dev/crypto/tls#Config). If a Go
  release lowered this default, token-gate would accept TLS 1.1 or older while the build still passed.

## Decision

We will use TLS 1.2 or later for every outgoing TLS connection of token-gate.

### Terms

- **outgoing TLS connection**: a connection in which token-gate is the TLS client, whichever server it connects to.

### Rules

#### Protocol version

- **R1** (`verify`, `server`). token-gate completes the handshake of an outgoing TLS connection only with TLS 1.2 or
  later. Where the server supports only TLS 1.1 or older, the handshake fails and token-gate sends no request over the
  connection.

### Implementation notes

Adds no requirement. A client that leaves `MinVersion` in `tls.Config` unset meets R1 through the default that P1
describes. Setting `MinVersion` to `tls.VersionTLS12` meets R1 without relying on that default.
````

### Message to the user

I drafted `docs/adr/0007-outgoing-tls-minimum-version.md` as `Proposed`.

- **No code change needed:** according to the notes, token-gate already behaves as ADR-0007 R1 requires. I still wrote the rule because the review chose this minimum. It makes a later change that lowers the version a violation.
- **Dependence on Go:** token-gate sets no minimum itself, so the result rests on Go's default. ADR-0007 P1 records that. I had no network access, so please check that the linked documentation matches the Go version you build with.
- **No check yet:** I know of no test for this, so the record has no **Confirmation** section. I suggest a test that connects token-gate's real client to a server limited to TLS 1.1 and expects the handshake to fail. It would cover both ADR-0007 R1 and ADR-0007 P1.
- **Layer tags:** I could not see which packages open outgoing connections, so I tagged ADR-0007 R1 with `verify` and `server`. Please correct that if needed.

Has the team signed off on the record? If so, give me the acceptance date, and I will set it to `Accepted`.
