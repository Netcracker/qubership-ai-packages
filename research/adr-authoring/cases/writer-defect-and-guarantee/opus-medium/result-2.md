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

token-gate ships as a container image and a Helm chart, and the chart is the only deployment that the repository
ships. Some operators run token-gate under Docker, without Kubernetes. Under Docker, no Kubernetes object, such as a
ConfigMap or a Secret, reaches the container. The operator sets environment variables and mounts files.

Under Docker, operators need to trust a private CA for the HTTPS calls to the identity provider. The README of the
platform base image `ghcr.io/example/platform-base` states its contract: its entrypoint, `/usr/bin/entrypoint.sh`, adds
every certificate in a `.crt`, `.cer`, or `.pem` file under `/tmp/cert` to the trust store of the container. Operators
mount a CA certificate there for every image of the platform.

## Decision

We will support token-gate under Docker without Kubernetes, configured by environment variables and mounted files alone.
We will ship a Compose example and start it in CI on every pull request.

### Rules

#### The service

- **R1** (`server`). token-gate starts and serves requests when its whole configuration comes from environment variables
  and mounted files, and when no Kubernetes API server is reachable.

#### The Compose example

- **R2** (`docker`). `deploy/docker/` holds a Compose file that starts token-gate and configures it by environment
  variables and mounted files alone.
- **R3** (`ci`). A workflow under `.github/workflows/` runs on every pull request. It builds the token-gate image from
  the code of the pull request and starts the Compose file under `deploy/docker/` with that image. The job fails unless
  `GET /ready` on that token-gate container returns HTTP 200.

### Implementation notes

Adds no requirement. Let the Compose file name the image through a variable with a default, such as
`${TOKEN_GATE_IMAGE:-ghcr.io/example/token-gate:latest}`, so that the CI job can pass the image it built. Poll
`GET /ready` with a short interval and an overall timeout, rather than calling it once right after the start. A private
CA needs no setting of token-gate: the operator mounts its certificate under `/tmp/cert`, as for every image of the
platform.

### Justification

Docker gives a container environment variables and mounted files, and nothing else that holds configuration. A setting
that only a Kubernetes object or the Kubernetes API can deliver would leave Docker operators without a way to set it
(R1). This includes the trust of a private CA, which the base image reads from mounted files.

The Compose example gives operators a working starting point (R2). Starting it on every pull request catches a change
that breaks the Docker deployment before it merges, so the support does not degrade unnoticed (R3).

### Alternatives considered

- **A1. Ship and support the Helm chart alone.** Operators without Kubernetes would have no supported way to run
  token-gate.

## Consequences

Negative:

- A feature that reads a Kubernetes object through the API, such as a watch on a ConfigMap, also needs a way to take
  the same setting from an environment variable or a mounted file (R1).
- Every pull request waits for the image build and the start of the Compose example (R3).

## Open points

- **O1.** The notes say that the CI job starts the Compose example and calls `GET /ready`. R3 assumes that the job
  builds the image from the pull request and fails unless `GET /ready` returns HTTP 200. The other answer is to start a
  published image, or to fail only when the call gets no response. `example-architect` decides. Affects R3.
````

### Message to the user

I wrote ADR-0007 with the status `Proposed`. Open point O1 records the two assumptions behind R3: the CI job builds the image from the pull request, and it fails unless `GET /ready` returns HTTP 200. Please confirm both or correct them.

I didn't add a rule for the open question from the meeting (binary as the entrypoint, or the base entrypoint with the binary as `CMD`). It's a defect, not a decision. The README of the base image and the platform's guide for service images already settle it: keep `/usr/bin/entrypoint.sh` and set the service's binary as `CMD`. `build/token-admin/Dockerfile` follows that contract. `build/token-gate/Dockerfile` replaces the entrypoint with `ENTRYPOINT ["/usr/local/bin/token-gate"]`, and no comment, record, or issue gives a reason. I suggest this issue. If one already exists, tell me its number.

- **Type:** Bug
- **Title:** token-gate image replaces the platform entrypoint, so certificates under `/tmp/cert` are not trusted
- **Body:** `build/token-gate/Dockerfile` ends with `ENTRYPOINT ["/usr/local/bin/token-gate"]`. This departs from the contract of `ghcr.io/example/platform-base`, whose README says that `/usr/bin/entrypoint.sh` adds the certificates under `/tmp/cert` to the trust store, runs `/app/init.d`, and then runs its arguments. It also departs from the platform's guide for service images, which says to keep that entrypoint and set the binary as `CMD`. The fix is to keep the base entrypoint and set `CMD ["/usr/local/bin/token-gate"]`, as `build/token-admin/Dockerfile` does. The chart runs the Pod with a read-only root file system, and the entrypoint writes to `/etc/ssl/certs` and `/usr/local/share/ca-certificates`. So the same fix adds `emptyDir` volumes at both paths in the chart.

Until that fix lands, a CA certificate mounted under `/tmp/cert` has no effect in token-gate, under Docker or in Kubernetes.

I tagged R1 with `server`, on the assumption that token-gate reads its configuration in `internal/server`. If the configuration is loaded somewhere else, such as under `cmd/`, the reading guide needs a layer for that path and R1 should carry its tag. Which path is it?

The notes name only `example-architect`. Who else approves, for example a maintainer of the CI workflows for R3?

## Request 2

### File: docs/adr/0007-refuse-tokens-that-name-none-or-an-hmac-algorithm.md

````markdown
# Refuse tokens whose header names `none` or an HMAC algorithm

## Status

Proposed

### Owner

`example-security-architect`

### Participants and approvers

- Security architect, `example-security-architect`: approves R1 and R2.

## Context

token-gate checks the token of each request before policy evaluation. `internal/verify` verifies the signature with the
`jwx` library. The documentation of `jwx` states that it refuses a token whose `alg` is `none` when it verifies a
signature. It accepts `HS256`, `HS384`, and `HS512` when the key set it gets holds a symmetric key. `internal/verify`
passes `jwx` every key that the JWKS of an issuer holds. So a symmetric key (`kty` `oct`) in a JWKS lets a token signed
with that key pass verification.

The JWKS of an issuer is public. Anyone who can fetch it can read a symmetric key in it and sign tokens with that key.

## Decision

We will refuse a token whose header names the algorithm `none` with the reason code `TOKEN_ALG_NONE`, and a token whose
header names `HS256`, `HS384`, or `HS512` with the reason code `TOKEN_ALG_SYMMETRIC`.

### Terms

- **request token**: the JWT that token-gate checks for a request before policy evaluation.
- **names the algorithm**: the header of a request token names the algorithm X when the `alg` parameter of its JWS
  protected header equals X, compared case-sensitively as RFC 7515, Section 4.1.1, requires.
- **reason code**: the code that token-gate returns with a refused request to say why it refused it. O1 asks where the
  response carries it.

### Rules

#### Signature algorithms

- **R1** (`verify`, `server`). token-gate refuses a request whose request token's header names the algorithm `none`,
  with HTTP 401 and the reason code `TOKEN_ALG_NONE`.
- **R2** (`verify`, `server`). token-gate refuses a request whose request token's header names the algorithm `HS256`,
  `HS384`, or `HS512`, with HTTP 401 and the reason code `TOKEN_ALG_SYMMETRIC`. The refusal holds whatever keys the
  JWKS of the issuer or the configuration of token-gate holds.

### Implementation notes

Adds no requirement. Read `alg` from the protected header before verifying the signature, and refuse the token there,
so that the result does not depend on the keys. Also pass `jwx` only the asymmetric keys of a JWKS, and leave out keys
whose `kty` is `oct`. A later change to the key handling then cannot let an HMAC token through. Map the two refusals to
their reason codes where `internal/server` builds the 401 response.

### Justification

`jwx` already refuses `none`. A rule of this record keeps that refusal if the library or its options change, and the
reason code of its own lets operators tell a token without a signature apart from a token with a bad signature (R1).

An HMAC key verifies and signs alike. A symmetric key in a JWKS is readable by anyone who fetches the JWKS, so anyone
can sign a token that would pass. The refusal therefore holds whatever keys token-gate holds (R2).

### Alternatives considered

- **A1. Accept `HS256`, `HS384`, and `HS512` with a shared secret per issuer, configured in token-gate.** Rejected by R2:
  token-gate would hold a key that signs tokens for the issuer, and every other holder of the secret could forge tokens
  as well.

## Consequences

Negative:

- An issuer whose JWKS holds a symmetric key and that signs tokens with `HS256`, `HS384`, or `HS512` gets every request
  refused with HTTP 401 after the upgrade (R2). A request with an `HS256` token, signed with an `oct` key from the
  issuer's JWKS, shows the change.
- A caller that matches the reason code that token-gate returned for a token naming `none` before this record gets
  `TOKEN_ALG_NONE` instead (R1).

## Open points

- **O1.** Where does the response carry the reason code: in a field of the response body, in a response header, or
  only in the log? R1 and R2 assume the same place that the other refusals of token-gate use. `example-security-architect`
  decides. Affects R1 and R2.
````

### Message to the user

I wrote ADR-0007 with the status `Proposed`. Open point O1 blocks acceptance: the notes don't say where the response carries the reason code. R1 and R2 assume it goes in the same place as the reason codes of the other refusals.

`jwx` already refuses `none`, but I still wrote that as rule R1. The security architect chose it for this system, and the reason code `TOKEN_ALG_NONE` is new. R2 isn't met yet: `internal/verify` passes `jwx` every key of the JWKS, and `jwx` accepts HMAC tokens when one of those keys is symmetric.

I need your answers to three questions:

1. RFC 7515 compares `alg` case-sensitively, and the terms follow it. So a header with `None` or `hs256` falls under neither rule, and gets whatever refusal token-gate gives an unknown algorithm. Should those values get `TOKEN_ALG_NONE` and `TOKEN_ALG_SYMMETRIC` too?
2. I couldn't read ADR-0001 to ADR-0006. If one of them defines the reason codes, the term **reason code** should point at that record, and O1 may then be settled. Which record is it?
3. Does a rule in ADR-0001 to ADR-0006 give a different reason code to a token that R1 or R2 also covers, such as an expired token whose header names `none`? If so, one of the two rules has to say which one wins. Which should win?

The notes name only `example-security-architect`. Who else approves?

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

token-gate opens TLS connections as a client, for example to fetch the JWKS of an issuer and to call the identity
provider. The Go 1.18 release notes state that the `crypto/tls` client uses TLS 1.2 as its default minimum version.
Since that release, a `tls.Config` whose `MinVersion` is zero refuses TLS 1.1 and older. token-gate sets no minimum
version of its own, so its connections use that default. Code that sets `MinVersion` to an older version, in token-gate
or in a library it uses, would allow TLS 1.0 or 1.1 again.

RFC 8996 deprecates TLS 1.0 and TLS 1.1.

## Decision

We will use TLS 1.2 or later for every outgoing TLS connection of token-gate.

### Terms

- **outgoing TLS connection**: a TLS connection that the token-gate process opens as the client, to any host. This
  includes a connection that a library opens inside that process.

### Rules

#### TLS versions

- **R1** (`verify`, `server`). Every outgoing TLS connection of token-gate uses TLS 1.2 or later. When the server offers
  only TLS 1.1 or older, token-gate fails the handshake and sends no data on that connection.

### Implementation notes

Adds no requirement. A `tls.Config` whose `MinVersion` is zero meets R1 under Go's default. Set
`MinVersion: tls.VersionTLS12` on each `tls.Config` that token-gate builds, so that R1 still holds if a library passes
its own configuration or the default changes. Nothing needs to migrate.

### Justification

TLS 1.0 and TLS 1.1 are deprecated and have known weaknesses. Go's default already refuses them, but a default doesn't
stop a later change from setting `MinVersion` lower to reach an old server. A rule makes such a change fail review (R1).

## Consequences

Negative:

- An identity provider or a JWKS endpoint that offers only TLS 1.1 or older can't be used with token-gate (R1).
````

### Message to the user

I wrote ADR-0007 with the status `Proposed`. It has no open point, so the team can set it to `Accepted`, with the date, once they sign off.

Go's `crypto/tls` client already refuses TLS 1.1 and older, but I still wrote the decision as rule R1, because the security architect chose it for this system. Today the code meets R1 through Go's default. The implementation notes suggest setting `MinVersion` explicitly, but that isn't required.

I tagged R1 with `verify` and `server` because I assumed the outgoing connections (the JWKS fetch and the calls to the identity provider) live in `internal/verify` and `internal/server`. If any other path opens a TLS connection, it needs a layer in the reading guide and its tag on R1. Which paths are they?

The notes name only `example-security-architect`. Who else approves?
