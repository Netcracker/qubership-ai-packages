## Request 1

### File: docs/adr/0007-support-token-gate-under-docker-without-kubernetes.md

````markdown
# Support token-gate under Docker without Kubernetes

## Status

Proposed

## Context

token-gate ships as a container image and a Helm chart. Operators also need to run it under Docker without Kubernetes.

Under Docker, operators need token-gate to trust a private CA for its HTTPS calls to the identity provider. The image
builds on `ghcr.io/example/platform-base`. According to the README of that base image, its entrypoint adds every
certificate in a `.crt`, `.cer`, or `.pem` file under `/tmp/cert` to the trust store of the container.

## Decision

We will support token-gate under Docker without Kubernetes, configured by environment variables and mounted files alone,
and keep a Compose example that CI starts on every pull request.

### Rules

#### Running under Docker

- **R1** (`server`, `verify`, `image`). Under Docker without Kubernetes, token-gate starts and serves requests with
  environment variables and mounted files as its only configuration. No setting and no function of token-gate requires a
  Kubernetes API or resource.

#### Compose example

- **R2** (`docker`). `deploy/docker/` holds a Compose example that runs token-gate configured by environment variables
  and mounted files alone.
- **R3** (`ci`). A CI job starts the Compose example under `deploy/docker/` on every pull request, calls `GET /ready` on
  token-gate, and fails when token-gate does not report that it is ready.

### Implementation notes

Adds no requirement. Have the CI job build the token-gate image from the source of the pull request, so that the
`GET /ready` call exercises the change under review.

## Consequences

Negative:

- token-gate cannot depend on a Kubernetes facility, such as reading a setting from the Kubernetes API (R1).
````

### Message to the user

I wrote ADR-0007 as `Proposed`. Once the team signs off, set it to `Accepted` and add the date.

**The entrypoint question is a bug, so the record has no rule or open point for it.** The base image README and the platform's guide for service images already settle it: keep the base entrypoint and set the binary as `CMD`. `build/token-gate/Dockerfile` overrides the entrypoint, and nothing records why. `build/token-admin/Dockerfile` already follows the convention.

Proposed issue:

- **Type:** Bug
- **Title:** token-gate image replaces the platform entrypoint, so certificates under `/tmp/cert` are not trusted
- **Contract:** the base image README, and the platform's guide for service images
- **Fix:** replace the `ENTRYPOINT` line with a `CMD` that runs token-gate. In the same change, add `emptyDir` volumes to the chart at `/etc/ssl/certs` and `/usr/local/share/ca-certificates`, because the root file system is read-only.
- **Checks:**
  - Under Docker and in the chart, a private CA mounted under `/tmp/cert` is trusted.
  - Public CAs are still trusted with the `emptyDir` volumes in place.
  - The scripts in `/app/init.d`, which would now run for token-gate, are safe for it.

Until this is fixed, operators cannot rely on `/tmp/cert` with token-gate. The CI job in ADR-0007 R3 only calls `GET /ready`, so it does not necessarily catch this.

I also left out a rule for mounting the CA under `/tmp/cert`, because the base image already guarantees that behavior.

If the team does have a reason to keep the binary as the entrypoint, tell me. That would be a decision to record, along with how operators then trust a private CA.

## Request 2

### File: docs/adr/0007-refuse-unsigned-and-hmac-signed-tokens.md

````markdown
# Refuse tokens that use the `none` algorithm or an HMAC algorithm

## Status

Proposed

## Context

token-gate checks the token of each request before policy evaluation, and `internal/verify` verifies signatures with the
`jwx` library:

- `jwx` refuses a token whose `alg` is `none` when it verifies a signature.
- `jwx` accepts `HS256`, `HS384`, and `HS512` when the key set holds a symmetric key.
- `internal/verify` passes `jwx` every key that the JWKS of an issuer holds.

## Decision

We will refuse tokens whose header names the algorithm `none`, `HS256`, `HS384`, or `HS512`, with HTTP 401 and a reason
code.

### Rules

#### Token algorithms

- **R1** (`verify`, `server`). token-gate refuses a token whose header names the algorithm `none` with HTTP 401 and the
  reason code `TOKEN_ALG_NONE`.
- **R2** (`verify`, `server`). token-gate refuses a token signed with `HS256`, `HS384`, or `HS512` with HTTP 401 and the
  reason code `TOKEN_ALG_SYMMETRIC`, including a token whose signature verifies with a key in the JWKS of its issuer.

### Implementation notes

Adds no requirement. Check the `alg` header before signature verification, so that each refusal gets its own reason code
instead of a general verification error from `jwx`. Test each of the four algorithm names. For the HMAC names, use an
issuer whose JWKS holds the matching symmetric key.

### Alternatives considered

- **A1. Accept HMAC-signed tokens with a shared secret per issuer.** The security review considered and rejected this
  option (R2).

## Consequences

Negative:

- A token signed with `HS256`, `HS384`, or `HS512` that verifies with a symmetric key in the JWKS of its issuer is no
  longer accepted (R2). An issuer that signs this way has to move to an asymmetric algorithm.
````

### Message to the user

I wrote ADR-0007 as `Proposed`. Once the team signs off, set it to `Accepted` and add the date.

- **Why was the shared secret option rejected?** The notes give no reason, so ADR-0007 does not state one. One likely argument is that anyone who holds an HMAC secret can also issue tokens. That is my inference, so please confirm the actual reason before it goes into the record.
- **Upgrade impact:** ADR-0007 R2 changes which tokens are accepted. Before you release it, check whether any configured issuer publishes a symmetric key or signs with HMAC.
- **Existing records:** I did not have the text of records 0001 to 0006. Before merging, check them for rules on refused tokens, such as a general reason code for a failed signature. An overlapping rule in an accepted record needs to be explicitly replaced in ADR-0007.

## Request 3

### File: docs/adr/0007-require-tls-1-2-or-later-for-outgoing-connections.md

````markdown
# Use TLS 1.2 or later for the outgoing connections of token-gate

## Status

Proposed

## Context

token-gate is written in Go and sets no minimum TLS version of its own.

### Premises

- **P1** (R1). The `crypto/tls` client of Go refuses TLS 1.1 and older when `Config.MinVersion` is not set
  ([`crypto/tls.Config`](https://pkg.go.dev/crypto/tls#Config)). If that default is lowered, a connection that relies on
  it can use a TLS version that R1 forbids.

## Decision

We will use TLS 1.2 or later for every outgoing TLS connection of token-gate.

### Rules

#### Outgoing connections

- **R1** (`verify`, `server`). Every outgoing TLS connection of token-gate uses TLS 1.2 or later. The handshake with a
  peer that offers only TLS 1.1 or older fails.

### Implementation notes

Adds no requirement. To check P1, connect a client that leaves `Config.MinVersion` unset to a test server whose maximum
version is TLS 1.1, and expect the handshake to fail.
````

### Message to the user

I wrote ADR-0007 as `Proposed`. Once the team signs off, set it to `Accepted` and add the date.

- **Why there is a rule although Go already does this:** the security architect chose this minimum for token-gate. ADR-0007 R1 also covers a later change that lowers `MinVersion` in some client.
- **Dependence on Go's default:** ADR-0007 P1 records it, and no existing check is named for it. The test in the implementation notes would cover it. Setting `MinVersion: tls.VersionTLS12` explicitly would remove the dependence, but ADR-0007 does not require that.
- **Reason for the decision:** the notes give none, such as a compliance requirement. If there is one, send it and I will add it.
- **Existing records:** I did not have the text of records 0001 to 0006. Before merging, check them for an existing rule on TLS versions.
