## Request 1

### File: docs/adr/0007-support-token-gate-under-docker-without-kubernetes.md

````markdown
# Support token-gate under Docker without Kubernetes, configured by environment variables and mounted files alone

## Status

Proposed

## Context

token-gate checks the token of each request before policy evaluation. It ships as a container image and a Helm chart,
and the chart runs it on Kubernetes. Some operators run containers with Docker and no Kubernetes. Without Kubernetes,
there are no ConfigMaps, no Secrets, and no Kubernetes API server. Docker offers environment variables and files
mounted into the container, and Kubernetes offers both too.

Under Docker, operators need token-gate to trust a private CA for its HTTPS calls to the identity provider. The images
of the platform build on `ghcr.io/example/platform-base`. Its README states this contract: its entrypoint,
`/usr/bin/entrypoint.sh`, adds every certificate in a `.crt`, `.cer`, or `.pem` file under `/tmp/cert` to the trust
store of the container, runs the scripts in `/app/init.d`, and then runs its arguments. Operators trust a private CA in
any image of the platform by mounting its certificate under `/tmp/cert`.

## Decision

We will support token-gate under Docker without Kubernetes, configured by environment variables and mounted files
alone, and we will ship a Compose example that CI starts on every pull request.

### Terms

- **setting**: any value that an operator supplies to token-gate to configure it.
- **Compose example**: the Compose file under `deploy/docker/` that R2 requires.

### Rules

#### Configuration

- **R1** (`server`). token-gate accepts each of its settings from an environment variable or from a file in its
  container, and it starts and serves requests without a Kubernetes API server.

#### The Compose example

- **R2** (`docker`). `deploy/docker/` holds a Compose file that starts token-gate and gives it every setting it needs
  through environment variables and mounted files alone.
- **R3** (`ci`). A CI job runs on every pull request, starts the Compose example, and calls `GET /ready` on
  token-gate. The job fails when `GET /ready` does not return HTTP 200.

### Implementation notes

Adds no requirement. Give the Compose example only the settings that token-gate needs to become ready, and mount the
files it reads from a directory beside the Compose file. Where a setting comes from a Secret in the chart today, give
it a file form that the chart and the Compose example can both mount.

### Justification

Environment variables and mounted files are the configuration inputs that both Docker and Kubernetes provide, so one
configuration path serves both, and an operator under Docker needs nothing from Kubernetes (R1). The Compose example
gives operators a working starting point, and it gives the CI job a fixed setup to start (R2). Starting the example on
every pull request shows a change that breaks the start under Docker before it merges, not when an operator upgrades
(R3).

### Alternatives considered

The meeting notes record no alternative.

## Consequences

Negative:

- Every new setting needs a form that an environment variable or a mounted file can carry (R1).
- Every pull request waits for the CI job of R3 to start the Compose example. Nobody has measured the time this adds.

## Open points

- **O1.** R3 assumes that a ready token-gate answers `GET /ready` with HTTP 200. The alternative is any 2xx status.
  @example-architect decides. Affects R3.
````

### Message to the user

I wrote ADR-0007 as `Proposed`. It has one open point, O1, which blocks acceptance. R3 assumes that `GET /ready` returns HTTP 200 when token-gate is ready. Should it accept any 2xx status instead?

The notes ask whether to keep the binary as the entrypoint or switch to the base entrypoint. That isn't a decision for the record. The base image's README and the platform's guide for service images already settle it: keep `/usr/bin/entrypoint.sh` and set the service's binary as `CMD`. `build/token-admin/Dockerfile` follows that contract. `build/token-gate/Dockerfile` replaces the entrypoint with `ENTRYPOINT ["/usr/local/bin/token-gate"]`, and no record, issue, or comment gives a reason. So it's a defect, and the record has no rule about it. I propose this issue instead:

- **Type:** Bug
- **Title:** token-gate image replaces the platform base entrypoint, so certificates under `/tmp/cert` are not trusted
- **Contract:** the README of `ghcr.io/example/platform-base` (its entrypoint adds the certificates under `/tmp/cert` to the trust store, runs `/app/init.d`, then runs its arguments) and the platform's guide for service images (keep that entrypoint, set the binary as `CMD`). `build/token-gate/Dockerfile` ends with `ENTRYPOINT ["/usr/local/bin/token-gate"]` instead of `CMD`.
- **Also in scope:** the base entrypoint writes to `/etc/ssl/certs` and `/usr/local/share/ca-certificates`. The chart runs the Pod with a read-only root file system, so it needs `emptyDir` volumes at both paths. Also check whether the chart sets `command` or `args` for token-gate, because their meaning changes once the binary moves from `ENTRYPOINT` to `CMD`.

The record states the base image's `/tmp/cert` contract in Context as a fact. It doesn't mention the issue or the fix. Operators get a private CA trusted under Docker once the fix lands.

The reading guide already maps `docker` to `deploy/docker/` and `ci` to `.github/workflows/`, so it needs no change.

## Request 2

### File: docs/adr/0007-refuse-tokens-with-alg-none-or-an-hmac-algorithm.md

````markdown
# Refuse a token whose algorithm is `none` or an HMAC algorithm

## Status

Proposed

## Context

token-gate checks the token of each request before policy evaluation. `internal/verify` verifies signatures with the
`jwx` library. According to its documentation and behavior, `jwx` refuses a token whose `alg` is `none` when it
verifies a signature. It accepts `HS256`, `HS384`, and `HS512` when the key set it gets holds a symmetric key.
`internal/verify` passes `jwx` every key that the JWKS of an issuer holds. An issuer publishes its JWKS for anyone who
verifies its tokens to read.

## Decision

We will refuse a request token whose `alg` header parameter is `none`, `HS256`, `HS384`, or `HS512` with HTTP 401 and
a reason code that names the cause.

### Terms

- **request token**: the token that token-gate checks for a request before policy evaluation.

### Rules

#### Refused algorithms

- **R1** (`verify`, `server`). When the `alg` header parameter of a request token is `none`, token-gate refuses the
  request before policy evaluation with HTTP 401 and the reason code `TOKEN_ALG_NONE`.
- **R2** (`verify`, `server`). When the `alg` header parameter of a request token is `HS256`, `HS384`, or `HS512`,
  token-gate refuses the request before policy evaluation with HTTP 401 and the reason code `TOKEN_ALG_SYMMETRIC`.
  This holds whatever keys the JWKS of the issuer holds, and whether or not the signature verifies.

### Implementation notes

Adds no requirement. Read the `alg` header parameter before key selection and signature verification, and map `none`
and the three HMAC algorithms to their reason codes there. `jwx` already refuses `none`, but its error doesn't carry
`TOKEN_ALG_NONE`. Leaving symmetric keys out of the key set that `internal/verify` passes `jwx` also keeps an HMAC
signature from verifying, but on its own it would produce a different reason code than R2 requires.

### Justification

A token with `alg` set to `none` carries no signature, so nothing ties it to its issuer. `jwx` refuses it already, and
a distinct reason code lets an operator tell this refusal apart from the others (R1).

An HMAC signature verifies with the same secret that creates it, so anyone who can verify such a token can also sign
one. An issuer's JWKS is readable by anyone who verifies its tokens. Given the behavior of `jwx` and `internal/verify`
in Context, we expect the following, though nobody has run it: an issuer's JWKS holds a key with `kty` `oct`, and a
token signed with `HS256` using that key's value passes verification. Anyone who reads that JWKS can then sign tokens
that token-gate accepts. Refusing the HMAC algorithms by name closes this path whatever an issuer publishes (R2).

### Alternatives considered

- **A1. Accept `HS256`, `HS384`, and `HS512` with a shared secret configured per issuer.** Rejected by R2. Every holder
  of the secret, token-gate included, could sign tokens for that issuer, so a leak at any verifier lets an attacker
  sign tokens. The secret would also have to be distributed to each verifier and rotated there.

## Consequences

Negative:

- An issuer that signs its tokens with `HS256`, `HS384`, or `HS512` loses access on upgrade (R2). A request token
  signed with `HS256` with a symmetric key that the issuer's JWKS holds passes today. After this change, it gets HTTP
  401 with `TOKEN_ALG_SYMMETRIC`. In return, a key published in a JWKS can no longer be used to sign tokens that
  token-gate accepts.
````

### Message to the user

I wrote ADR-0007 as `Proposed`. It has no open points, so it can be accepted once the team signs off.

The `jwx` documentation already guarantees that a token with `alg` `none` is refused. R1 is still a rule, because the security review decided the HTTP status and the reason code `TOKEN_ALG_NONE`, which `jwx` doesn't provide.

The notes say why A1 was rejected but not the reasoning. The reasons in the Justification and under A1 are mine. I based them on how HMAC works and on the facts about `jwx` and `internal/verify`. The case of a symmetric key in an issuer's JWKS is a prediction, not an observed result. Can @example-security-architect confirm or correct these reasons?

I couldn't search records 0001 to 0006 for rules about the same cases. Does any of them set the status or the reason code for a token whose signature doesn't verify, or for a token with an unknown algorithm? R2 refuses an HMAC token with `TOKEN_ALG_SYMMETRIC` even when its signature fails. If an accepted record gives that case another reason code, this record has to replace that rule under **Related ADRs** before it can be accepted.

## Request 3

### File: docs/adr/0007-use-tls-1-2-or-later-for-outgoing-connections.md

````markdown
# Use TLS 1.2 or later for every outgoing TLS connection of token-gate

## Status

Proposed

## Context

token-gate opens TLS connections as a client, such as its HTTPS calls to the identity provider. Go's `crypto/tls`
client refuses TLS 1.1 and older by default, and token-gate sets no minimum version of its own. RFC 8996 deprecates
TLS 1.0 and TLS 1.1.

## Decision

We will open every outgoing TLS connection of token-gate at TLS 1.2 or later.

### Terms

- **outgoing TLS connection**: a TLS connection that the token-gate process opens as the client, including one that a
  library opens inside that process.

### Rules

#### TLS version

- **R1** (`verify`, `server`). token-gate completes the handshake of an outgoing TLS connection only at TLS 1.2 or
  later. When the server supports only TLS 1.1 or older, the handshake fails, and token-gate sends no request on that
  connection.

### Implementation notes

Adds no requirement. Set `MinVersion` to `tls.VersionTLS12` in each `tls.Config` that token-gate builds for a client.
Then R1 doesn't depend on the defaults of the Go release that builds the binary. A library that opens connections with
its own `tls.Config` keeps that library's defaults, so check them when you add such a library. A test against a TLS
server that offers only TLS 1.1 shows that the handshake fails.

### Justification

RFC 8996 deprecates TLS 1.0 and TLS 1.1, so a connection at either version doesn't meet the security baseline of the
service (R1).

### Alternatives considered

The meeting notes record no alternative.

## Consequences

Negative:

- token-gate can't reach a server that supports only TLS 1.1 or older (R1). With Go's client default, that is already
  the case today, so existing installations see no change on upgrade.
````

### Message to the user

I wrote ADR-0007 as `Proposed`. It has no open points.

The security architect made a decision here, so it gets rule R1 even though Go's `crypto/tls` default may already satisfy it. The notes say token-gate sets no minimum version of its own. That means R1 depends on the defaults of the Go release and its runtime settings. I couldn't check whether a `GODEBUG` setting can lower the client minimum in the Go version that `go.mod` pins. To make R1 independent of the defaults, the Implementation notes recommend setting `MinVersion` explicitly.

I tagged R1 with `verify` and `server` without reading the code. I assumed outgoing connections, such as the calls to the identity provider, are made in `internal/verify` and `internal/server`. Does token-gate open outgoing TLS connections from code outside those two packages? If so, the rule needs those layers too.

The record covers token-gate only, not token-admin. Should the same requirement apply to token-admin? If so, that's a separate decision, so it would need its own record.
