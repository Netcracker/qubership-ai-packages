## Request 1

### File: docs/adr/0007-support-token-gate-under-docker-without-kubernetes.md

````markdown
# Support token-gate under Docker without Kubernetes, configured by environment variables and mounted files

## Status

Proposed

### Owner

`example-architect`

### Participants and approvers

- Architect, `example-architect`: approves R1 to R3.

## Context

token-gate ships as a container image and as a Helm chart for Kubernetes. Some operators run containers under Docker
without Kubernetes. Under Docker, a container has no Kubernetes API, no ConfigMap, and no Secret. It gets its
configuration from environment variables and from files that the operator mounts.

token-gate calls the identity provider over HTTPS. An operator whose identity provider presents a certificate from a
private CA needs the container to trust that CA.

Both images of the repository build on the platform base image `ghcr.io/example/platform-base`. The README of the base
image states the contract of its entrypoint, `/usr/bin/entrypoint.sh`. The entrypoint adds every certificate in a
`.crt`, `.cer`, or `.pem` file under `/tmp/cert` to the trust store of the container, runs the scripts in `/app/init.d`,
and then runs its arguments. Operators of every image of the platform trust a private CA by mounting its certificate
under `/tmp/cert`.

## Decision

We will support token-gate under Docker without Kubernetes, configured by environment variables and mounted files
alone, and keep a Compose example in the repository that CI starts on every pull request.

### Terms

- **mounted file**: a file that the operator places in the container's file system with a bind mount or a volume.
- **Compose example**: the Compose file under `deploy/docker/` that R2 requires.

### Rules

#### Configuration

- **R1** (`server`). token-gate accepts every setting from an environment variable or from a mounted file. No setting
  of token-gate requires the Kubernetes API, a Kubernetes service account, or any other source.

#### The Compose example

- **R2** (`docker`). `deploy/docker/` holds a Compose file that runs the token-gate image, configured by environment
  variables and mounted files alone, together with every other service that token-gate needs for `GET /ready` to
  return a 2xx status.
- **R3** (`ci`). A workflow under `.github/workflows/` runs on every pull request, starts the Compose example, and fails
  unless `GET /ready` on token-gate returns a 2xx status within `<readiness timeout>`.

### Implementation notes

Adds no requirement. Let the Compose example use a stub identity provider that runs in the same Compose project, so
that the CI job needs no network access outside the runner. Pass secrets as mounted files rather than as environment
variables, so that `docker inspect` does not show them.

### Justification

Environment variables and mounted files are the configuration sources that Docker gives a container, so a setting that
needs any other source would make token-gate unusable under Docker (R1). Operators trust a private CA through the
`/tmp/cert` contract of the base image, as they do for every other image of the platform, so the Docker support needs
no mechanism of its own for it.

A Compose example in the repository gives operators a starting point that matches the current release (R2). Starting it
on every pull request catches a change that breaks the Docker support before it merges, instead of in an operator's
deployment (R3).

### Alternatives considered

- **A1. Support token-gate only through the Helm chart on Kubernetes.** Operators without Kubernetes would have to run
  a cluster for one service.

## Consequences

Positive:

- An operator can try token-gate on one machine with `docker compose up`.

Negative:

- Every new setting needs a form that an environment variable or a mounted file can carry (R1).
- Every pull request runs one more CI job, which builds the image and starts the Compose example (R3).

## Open points

- **O1.** How long may token-gate take to return a 2xx status on `GET /ready` before the CI job of R3 fails? The value
  replaces `<readiness timeout>` in R3. `example-architect` decides. Affects R3.
````

### Message to the user

I wrote ADR-0007 as `Proposed` with three rules: the configuration sources (R1), the Compose example under `deploy/docker/` (R2), and the CI job that starts it and calls `GET /ready` (R3). It can't be accepted until O1 is answered. The notes give no timeout for the readiness call, so R3 has the placeholder `<readiness timeout>`. Please tell me the value.

The open question about the entrypoint isn't a decision, so I left it out of the record. The base image's README defines the entrypoint contract, and the platform's guide for service images says to keep that entrypoint and set the binary as `CMD`. `build/token-gate/Dockerfile` departs from that contract with `ENTRYPOINT ["/usr/local/bin/token-gate"]`, and no record or issue gives a reason for it. `build/token-admin/Dockerfile` already follows the contract. That makes this a defect, and I propose this issue:

- **Type:** Bug
- **Title:** token-gate image replaces the platform entrypoint, so certificates under `/tmp/cert` are not trusted
- **Contract:** the README of `ghcr.io/example/platform-base` (`/usr/bin/entrypoint.sh` adds the certificates under `/tmp/cert` to the trust store, runs `/app/init.d`, then runs its arguments) and the platform's guide for service images (keep that entrypoint, set the service's binary as `CMD`).
- **Fix:** in `build/token-gate/Dockerfile`, replace the `ENTRYPOINT` line with `CMD ["/usr/local/bin/token-gate"]`. The chart runs the Pod with a read-only root file system, and the entrypoint writes to `/etc/ssl/certs` and `/usr/local/share/ca-certificates`. So the same issue should add `emptyDir` volumes at those two paths in the chart under `helm/`.

Shall I open it? Until it's fixed, operators can't trust a private CA by mounting it under `/tmp/cert`, either under Docker or on Kubernetes. If the `ENTRYPOINT` line is deliberate, tell me why. It then becomes a decision and gets a rule.

Some other points:

- I tagged R1 `server` because the reading guide has no layer for configuration loading. If that code lives outside `internal/server`, tell me the path and I'll fix the tag.
- I didn't put a `/tmp/cert` mount in the Implementation notes. It does nothing until the entrypoint issue is fixed.
- The notes give no reason for rejecting a Kubernetes-only deployment. The Justification and A1 are my own reading, so please check that they match the architect's reasons.

## Request 2

### File: docs/adr/0007-refuse-tokens-whose-algorithm-is-none-or-hmac.md

````markdown
# Refuse tokens whose algorithm is `none` or an HMAC algorithm

## Status

Proposed

### Owner

`example-security-architect`

### Participants and approvers

- Security architect, `example-security-architect`: approves R1 to R3.

## Context

token-gate checks the token of each request before policy evaluation. `internal/verify` verifies the signature of a
token with the `jwx` library, and passes `jwx` every key that the JWKS of the token's issuer holds.

The `jwx` library refuses a token whose `alg` is `none` when it verifies a signature. When the key set holds a symmetric
key, `jwx` accepts a token signed with `HS256`, `HS384`, or `HS512`. An HMAC key both signs and verifies, so a party that
holds a symmetric key can create tokens as well as verify them.

## Decision

We will refuse, with HTTP 401 and a reason code of its own, every token whose header names the algorithm `none` or an
HMAC algorithm, and we will accept no HMAC-signed token from any issuer.

### Terms

- **token**: the token that token-gate checks on a request before policy evaluation.
- **algorithm of a token**: the value of the `alg` parameter in the token's JOSE header.

### Rules

#### Refused algorithms

- **R1** (`verify`, `server`). token-gate refuses a token whose algorithm is `none` with HTTP 401 and the reason code
  `TOKEN_ALG_NONE`.
- **R2** (`verify`, `server`). token-gate refuses a token whose algorithm is `HS256`, `HS384`, or `HS512` with HTTP 401
  and the reason code `TOKEN_ALG_SYMMETRIC`, whatever keys the JWKS of the token's issuer holds.

#### Precedence over other checks

- **R3** (`verify`, `server`). A token that R1 or R2 refuses gets the reason code that R1 or R2 names, also where the
  token fails another check of token-gate.

### Implementation notes

Adds no requirement. Check the algorithm of a token before signature verification and before any claim check. Leave
symmetric keys (`kty` `oct`) out of the key set that `internal/verify` passes to `jwx`, so that a symmetric key
published in a JWKS cannot verify a token if the algorithm check is later bypassed.

### Justification

A token whose algorithm is `none` carries no signature. The `jwx` library refuses it already, but a reason code of its
own lets a client and an operator tell this refusal apart from a bad signature (R1).

An issuer's JWKS is public, so a symmetric key in it lets anyone who reads the JWKS create tokens that verify. A token
whose header names an HMAC algorithm is also the usual vector for algorithm confusion, where an attacker signs with HMAC
and uses a public key as the secret. Refusing every HMAC algorithm, whatever the key set holds, closes both paths (R2).
The algorithm check reports the most specific reason, because the outcome of later checks on such a token means nothing
(R3).

### Alternatives considered

- **A1. Accept HMAC with a shared secret per issuer, configured in token-gate.** Rejected by R2: every party that holds
  a shared secret can create tokens for that issuer, and token-gate would have to store and rotate one secret for each
  issuer.

## Consequences

Negative:

- After an upgrade, token-gate refuses every token signed with `HS256`, `HS384`, or `HS512` with HTTP 401, including
  tokens of an issuer whose JWKS holds a symmetric key that token-gate used to accept. There is no transition setting
  (R2).

## Open points

- **O1.** R3 assumes that the algorithm check takes precedence over every other check, so a token that R1 or R2
  refuses always gets `TOKEN_ALG_NONE` or `TOKEN_ALG_SYMMETRIC`. The other answer is that another check, such as
  expiry, reports first. `example-security-architect` decides. Affects R3.
````

### Message to the user

I wrote ADR-0007 as `Proposed`. R1 covers `none` and R2 covers `HS256`, `HS384`, and `HS512`. R3 covers a token that fails both the algorithm check and another check. The notes don't say which reason code wins in that case. I assumed the algorithm code wins, and O1 asks the security architect to confirm. The record can be accepted once O1 is settled.

R1 is a rule even though `jwx` already refuses `alg: none`, because the 401 and the reason code `TOKEN_ALG_NONE` were decided for this system. R2 changes what existing installations get: an issuer whose JWKS holds a symmetric key gets 401 for its HMAC-signed tokens after the upgrade. The Negative consequence states this.

I couldn't read ADR-0001 to ADR-0006. If one of them defines the reason code field of a refusal, or the order of the token checks, tell me. I'll add a pointer under **Terms** and resolve the precedence with R3.

The notes give no reasons for the decision or for rejecting a shared secret per issuer. The Justification and A1 are my own reading, so please check that they match the security architect's reasons.

## Request 3

### File: docs/adr/0007-use-tls-1-2-or-later-for-outgoing-connections.md

````markdown
# Use TLS 1.2 or later for every outgoing TLS connection of token-gate

## Status

Proposed

### Owner

`example-security-architect`

### Participants and approvers

- Security architect, `example-security-architect`: approves R1.

## Context

token-gate opens TLS connections to other services, such as the identity provider. Go's `crypto/tls` client uses TLS
1.2 as its default minimum version. The Go documentation of `GODEBUG` lists the `tls10server` setting, which lowers that
default to TLS 1.0. An environment variable or a `godebug` directive can set it. RFC 8996 deprecates TLS 1.0 and TLS
1.1.

## Decision

We will open every outgoing TLS connection of token-gate with TLS 1.2 or later.

### Terms

- **outgoing TLS connection**: a TLS connection in which token-gate is the client.

### Rules

#### Protocol version

- **R1** (`verify`, `server`). token-gate completes an outgoing TLS connection only with TLS 1.2 or later, for every
  value of `GODEBUG`. Where the server supports only TLS 1.1 or older, the handshake fails and token-gate sends no
  request over that connection.

### Implementation notes

Adds no requirement. Set `MinVersion: tls.VersionTLS12` in every `tls.Config` that an outgoing client of token-gate uses,
so that the minimum does not depend on the Go toolchain or on `GODEBUG`. A test can start an `httptest` TLS server with
`MaxVersion: tls.VersionTLS11`, run token-gate's client against it with `GODEBUG=tls10server=1`, and expect the
handshake to fail.

### Justification

RFC 8996 deprecates TLS 1.0 and TLS 1.1, and the services that token-gate calls carry the keys that token verification
depends on (R1). An explicit minimum keeps the version under this record's control rather than under a setting that an
operator or a `go.mod` directive can change (R1).

### Alternatives considered

- **A1. Rely on the default minimum version of Go's `crypto/tls` client, with no minimum of token-gate's own.**
  Rejected by R1: `GODEBUG=tls10server=1` lowers the default to TLS 1.0.

## Consequences

Negative:

- token-gate cannot call a service that supports only TLS 1.1 or older, and no setting changes that (R1).
````

### Message to the user

I wrote ADR-0007 as `Proposed` with one rule, R1. It has no open points, so the security architect can accept it.

R1 is a rule even though Go's client already refuses TLS 1.1 and older by default, because the security architect decided it for this system. The Go default is not fixed, though. `GODEBUG=tls10server=1`, set as an environment variable or as a `godebug` directive in `go.mod`, lowers it to TLS 1.0. So R1 applies for every value of `GODEBUG`, and meeting it needs a code change: token-gate has to set `MinVersion` itself. If the architect meant to rely on the Go default alone, R1 has to be narrowed to the default `GODEBUG`. Please confirm which reading is meant.

I tagged R1 with both Go layers, `verify` and `server`, because I couldn't see which code opens outgoing connections. If only one of them does, tell me and I'll drop the other tag.

The notes give no reason for the decision. The Justification and A1 are my own reading, so please check that they match the security architect's reasons.
