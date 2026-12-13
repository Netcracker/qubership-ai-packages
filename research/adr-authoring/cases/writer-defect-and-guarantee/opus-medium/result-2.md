## Request 1

### File: docs/adr/0007-support-token-gate-under-docker-without-kubernetes.md

````markdown
# Support token-gate under Docker without Kubernetes

## Status

Proposed

### Owner

`example-architect`

### Participants and approvers

- Architect, `example-architect`: approves R1 to R3.

## Context

token-gate checks the token of each request before policy evaluation. It ships as a container image, built by
`build/token-gate/Dockerfile`, and as a Helm chart. The chart is the only way to deploy it that the repository
describes, and no check shows that the image starts outside the chart.

Some operators run containers under Docker without Kubernetes. token-gate calls the identity provider over HTTPS, and
these operators often need to trust a private CA for those calls.

The image builds on `ghcr.io/example/platform-base`. The README of that base image states its contract: its
entrypoint, `/usr/bin/entrypoint.sh`, adds every certificate in a `.crt`, `.cer`, or `.pem` file under `/tmp/cert` to
the trust store of the container, runs the scripts in `/app/init.d`, and then runs its arguments. The platform's guide
for service images says to keep that entrypoint and to set the service's binary as `CMD`. Operators of every image of
the platform trust a private CA by mounting its certificate under `/tmp/cert`.

## Decision

We will support token-gate under Docker without Kubernetes, configured by environment variables and mounted files
alone, and keep a Compose example that CI starts on every pull request.

### Terms

- **Docker deployment**: a token-gate container that Docker Engine or Docker Compose starts, with no Kubernetes API
  that the container can reach.
- **mounted file**: a file that the container reads from a bind mount or a Docker volume.

### Rules

#### Configuration

- **R1** (`server`). Every setting of token-gate can be given by an environment variable or by a mounted file.
  token-gate reads no setting from the Kubernetes API.

#### The Compose example

- **R2** (`docker`). `deploy/docker/` holds a Compose file that starts token-gate in a Docker deployment, with every
  setting it needs given by an environment variable or by a mounted file.
- **R3** (`ci`). On every pull request, a CI job builds the token-gate image from the pull request's commit, starts
  the Compose file of R2 with that image, and calls `GET /ready`. The job fails when `GET /ready` does not return
  HTTP 200 within `<readiness timeout>`.

### Implementation notes

Adds no requirement. Put a commented-out bind mount of a CA certificate under `/tmp/cert` in the Compose file. Then an
operator who needs a private CA finds the platform's way to trust it in the example. In the CI job,
`docker compose up --wait` with a health check on `GET /ready` starts the example and waits for it in one step.

### Justification

Operators who do not run Kubernetes can run token-gate with the tools they already have, and a setting read from the
Kubernetes API would have no source in a Docker deployment (R1, R2). A Compose example that no check starts drifts as
settings are added. Starting it on every pull request finds a setting that the example lacks before a release does
(R2, R3).

### Alternatives considered

- **A1. Keep the Helm chart as the only supported deployment.** Operators without Kubernetes would have to work out
  the settings and the trust of a private CA on their own, and no check would show that the image starts outside the
  chart.

## Consequences

Positive:

- A developer can run token-gate locally from the Compose example, with no cluster.

Negative:

- Every pull request pays for an image build and a start of the Compose example (R3).
- A setting that only Kubernetes can provide, such as one read from a ConfigMap through the API, cannot be added (R1).

## Open points

- **O1.** R3 needs the time that the CI job waits for `GET /ready`. `example-architect` decides the value of
  `<readiness timeout>`. Affects R3.
- **O2.** R3 assumes that the CI job builds the image from the pull request's commit. The other answer is that the job
  pulls the latest published image, which would not test the change. `example-architect` decides. Affects R3.
````

### Message to the user

I wrote ADR-0007 with the status `Proposed`. Two open points block acceptance: O1 asks for the readiness timeout of the CI job, and O2 asks whether the job builds the image from the pull request's commit. `docs/adr/README.md` stays as it is, because it already maps `docker` to `deploy/docker/` and `ci` to `.github/workflows/`. I tagged R1 `server` because I couldn't see where the configuration is loaded. If that code lives in another layer, tell me and I'll change the tag.

The record has no rule about the entrypoint, because the question in the notes isn't open. The base image's README and the platform's guide for service images already settle it: keep `/usr/bin/entrypoint.sh` and set the binary as `CMD`. `build/token-gate/Dockerfile` breaks that contract with `ENTRYPOINT ["/usr/local/bin/token-gate"]`, and no record or issue gives a reason. That makes it a defect, not a decision. I suggest opening this issue:

- **Type:** Bug
- **Title:** token-gate image replaces the platform entrypoint, so certificates under `/tmp/cert` are not trusted
- **Body:** The README of `ghcr.io/example/platform-base` says that `/usr/bin/entrypoint.sh` adds the certificates under `/tmp/cert` to the trust store. The platform's guide for service images says to keep that entrypoint and to set the service's binary as `CMD`. `build/token-gate/Dockerfile` ends with `ENTRYPOINT ["/usr/local/bin/token-gate"]`, so the platform entrypoint never runs. `build/token-admin/Dockerfile` follows the contract with `CMD ["token-admin"]`. Fix: remove the `ENTRYPOINT` line and end with `CMD ["/usr/local/bin/token-gate"]`. The chart runs the Pod with a read-only root file system, and the entrypoint writes to `/etc/ssl/certs` and `/usr/local/share/ca-certificates`. So the same change adds `emptyDir` volumes at both paths in the chart.

Docker operators can't trust a private CA through `/tmp/cert` until that issue is fixed. Was the `ENTRYPOINT` line deliberate? If so, tell me why, and I'll record it as a decision with a rule.

I had no checkout of ADR-0001 to ADR-0006, so I couldn't search them for rules on configuration sources. If one of them requires a setting that only Kubernetes provides, it conflicts with R1, and the overlapping part of it needs to be superseded.

## Request 2

### File: docs/adr/0007-refuse-tokens-signed-with-none-or-an-hmac-algorithm.md

````markdown
# Refuse tokens signed with `none` or an HMAC algorithm

## Status

Proposed

### Owner

`example-security-architect`

### Participants and approvers

- Security architect, `example-security-architect`: approves R1 and R2.

## Context

token-gate checks the token of each request before policy evaluation. `internal/verify` verifies the token's signature
with the `jwx` library. `jwx` refuses a token whose `alg` is `none` when it verifies a signature. It accepts `HS256`,
`HS384`, and `HS512` when the key set holds a symmetric key, and `internal/verify` passes it every key that the JWKS of
an issuer holds.

An HMAC key signs and verifies alike, so anyone who holds the key can sign a token that the key verifies. A JWKS
publishes the keys that verify an issuer's tokens.

## Decision

We will refuse every token whose header names the algorithm `none` or an HMAC algorithm, each with its own reason code.

### Terms

- **token**: the token that token-gate checks for a request before policy evaluation.
- **header algorithm**: the value of the `alg` member of the token's JOSE header, compared case-sensitively, as
  RFC 7515 compares it.

### Rules

#### Refused algorithms

- **R1** (`verify`, `server`). token-gate refuses a token whose header algorithm is `none` with HTTP 401 and the reason
  code `TOKEN_ALG_NONE`, also where the token fails another check.
- **R2** (`verify`, `server`). token-gate refuses a token whose header algorithm is `HS256`, `HS384`, or `HS512` with
  HTTP 401 and the reason code `TOKEN_ALG_SYMMETRIC`, also where the token fails another check. This holds whatever
  keys the JWKS of the token's issuer holds, and whether or not the signature matches one of them.

### Implementation notes

Adds no requirement. Read the header algorithm before any signature check, and refuse the token there, so that no key
of the JWKS is tried. `jwx` refuses `none` with an error of its own, so the check of the header comes first. Also
leave the keys whose `kty` is `oct` out of the key set that `internal/verify` passes to `jwx`. Then a symmetric key
can't verify a token, even if the header check is bypassed. Test each of `none`, `HS256`, `HS384`, and `HS512` against
a JWKS that holds a matching symmetric key.

### Justification

A token whose header algorithm is `none` carries no signature, so accepting it would let any caller choose its own
claims (R1). A symmetric key in a JWKS is readable by everyone the JWKS is published to, and each of them could sign a
token that token-gate accepts (R2). Separate reason codes let an operator tell a token with a refused algorithm from an
expired or forged one (R1, R2).

### Alternatives considered

- **A1. Accept `HS256`, `HS384`, and `HS512` with a shared secret per issuer.** Rejected by R2: every holder of the
  secret, token-gate included, could sign tokens for that issuer as well as verify them.

## Consequences

Negative:

- After an upgrade, every token of an issuer that signs with `HS256`, `HS384`, or `HS512` is refused with
  `TOKEN_ALG_SYMMETRIC` (R2). Such an issuer has to move to an asymmetric algorithm before token-gate is upgraded.

Follow-ups:

- Ask the owners of every issuer that signs with `HS256`, `HS384`, or `HS512` to move to an asymmetric algorithm
  before the upgrade.

## Open points

- **O1.** R1 and R2 assume that their reason code wins where the token also fails another check, such as expiry. The
  other answer is that the check that runs first decides the reason code. `example-security-architect` decides.
  Affects R1 and R2.
- **O2.** The header algorithm is compared case-sensitively, so a token whose header algorithm is `None` or `NONE`
  falls outside R1. The answers are to keep R1 as it is, or to widen it to every spelling of `none` that differs only
  in case. `example-security-architect` decides. Affects R1.
````

### Message to the user

I wrote ADR-0007 with the status `Proposed`. Two open points block acceptance:

- **O1:** Does `TOKEN_ALG_NONE` or `TOKEN_ALG_SYMMETRIC` win when the token also fails another check, such as expiry?
- **O2:** Should `None` and `NONE` also get `TOKEN_ALG_NONE`?

R2 isn't met today. `internal/verify` passes every key of the JWKS to `jwx`, so a JWKS that holds a symmetric key gets an `HS256`, `HS384`, or `HS512` token accepted.

I had no checkout of ADR-0001 to ADR-0006, so I couldn't search them for rules on the same cases. Check for any rule that gives a token with a failed signature another status or reason code, or that lists accepted algorithms. If one is accepted and decides these tokens differently, the conflicting part has to be superseded. Tell me which rule it is and I'll name it under **Related ADRs**. Also tell me which record defines reason codes, if one does, so I can point the record at it.

## Request 3

### File: docs/adr/0007-use-tls-1-2-or-later-for-outgoing-tls-connections.md

````markdown
# Use TLS 1.2 or later for every outgoing TLS connection of token-gate

## Status

Proposed

### Owner

`example-security-architect`

### Participants and approvers

- Security architect, `example-security-architect`: approves R1.

## Context

token-gate opens outgoing TLS connections, such as its HTTPS calls to identity providers. Since Go 1.18, the client of
Go's `crypto/tls` offers TLS 1.2 or later by default, and fails a connection to a server that supports only TLS 1.1 or
older. token-gate sets no minimum version of its own. Since Go 1.22, the GODEBUG setting `tls10server=1` lowers the
default minimum version of clients and servers to TLS 1.0. That setting can come from `go.mod`, from a `//go:debug`
directive, or from the `GODEBUG` environment variable. RFC 8996 deprecates TLS 1.0 and TLS 1.1.

## Decision

We will use TLS 1.2 or later for every outgoing TLS connection of token-gate.

### Terms

- **outgoing TLS connection**: a TLS connection that token-gate opens as the client, to any host.

### Rules

#### TLS version

- **R1** (`verify`, `server`). Every outgoing TLS connection uses TLS 1.2 or later. Where the server supports only
  TLS 1.1 or older, token-gate fails the connection.

### Implementation notes

Adds no requirement. Go's default meets R1 as long as no `tls.Config` of token-gate sets `MinVersion` below
`tls.VersionTLS12`, and no `tls10server=1` setting applies. Setting `MinVersion: tls.VersionTLS12` in every
`tls.Config` that token-gate creates keeps R1 met even when such a setting applies.

### Justification

TLS 1.0 and TLS 1.1 are deprecated, and a connection over them protects the keys and responses that token-gate fetches
less well than TLS 1.2 does (R1).

### Alternatives considered

- **A1. Allow TLS 1.0 and TLS 1.1 for a server that supports nothing newer.** Rejected by R1: the connection would use
  a deprecated protocol version.

## Consequences

Negative:

- token-gate can't reach a server that supports only TLS 1.1 or older, such as an old identity provider (R1).

## Open points

- **O1.** Does R1 hold where an operator sets `GODEBUG=tls10server=1`? If it does, token-gate has to set `MinVersion`
  to `tls.VersionTLS12` in every `tls.Config` it creates. If it doesn't, R1 covers only the configuration that the
  repository ships, and token-gate may rely on Go's default. `example-security-architect` decides. Affects R1.
````

### Message to the user

I wrote ADR-0007 with the status `Proposed`. Go's `crypto/tls` already provides TLS 1.2 or later, but R1 is still a rule, because the security architect chose this requirement for token-gate.

O1 blocks acceptance. Go 1.22 and later lower the default minimum version to TLS 1.0 when `GODEBUG=tls10server=1` is set. Should R1 also hold in that case? If it should, token-gate has to set `MinVersion` explicitly. If it shouldn't, Go's default meets R1 as the code stands.

I had no checkout, so I couldn't confirm that no `tls.Config` and no `godebug` line in `go.mod` lowers the version today. I tagged R1 `verify` and `server` on the assumption that the outgoing calls live there. Tell me if another layer opens TLS connections. I also couldn't search ADR-0001 to ADR-0006 for a rule on TLS versions. If one exists, the two need reconciling before this record is accepted.
