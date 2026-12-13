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

token-gate ships as a container image, built by `build/token-gate/Dockerfile`, and as a Helm chart under `helm/`. The
repository offers no other supported way to run it. Some operators run their services with Docker and no Kubernetes,
and they need to run token-gate the same way.

Under Docker, token-gate makes HTTPS calls to the identity provider. Some operators' identity providers use a
certificate issued by a private CA. On the platform, an operator trusts such a CA by mounting its certificate under
`/tmp/cert`, as for every image of the platform.

The README of the platform base image, `ghcr.io/example/platform-base`, states its contract. Its entrypoint,
`/usr/bin/entrypoint.sh`, adds every certificate in a `.crt`, `.cer`, or `.pem` file under `/tmp/cert` to the trust
store of the container. It then runs the scripts in `/app/init.d`, and then runs its arguments. The platform's guide for
service images says to keep that entrypoint and to set the service's binary as `CMD`.

## Decision

We will support token-gate under Docker without Kubernetes, configured by environment variables and mounted files alone.
We will also keep a Compose example in the repository, and CI will start it on every pull request.

### Terms

- **Docker deployment**: token-gate running in a container that Docker Engine starts, directly or through Docker
  Compose, where the container can reach no Kubernetes API server.

### Rules

#### Configuration

- **R1** (`server`). In a Docker deployment, token-gate starts and serves requests with its whole configuration taken
  from environment variables and from files in its container's file system. token-gate reads no setting from a
  Kubernetes API.

#### The Compose example

- **R2** (`docker`). `deploy/docker/` holds a Compose file that runs token-gate in a Docker deployment from the image
  that `build/token-gate/Dockerfile` builds. The Compose file passes token-gate its configuration only as environment
  variables and mounted files.
- **R3** (`ci`). A workflow under `.github/workflows/` runs on every pull request. It builds the token-gate image from
  the pull request's commit and starts the Compose file of R2 with that image. The workflow fails when `GET /ready` on
  token-gate has not returned HTTP 200 within `<readiness timeout>` of the start.

### Implementation notes

Adds no requirement. The chart can pass token-gate the same configuration by mounting ConfigMaps and Secrets as files
and by setting environment variables, so that the chart and a Docker deployment use the same configuration path. In CI,
a Compose override file or an image tag taken from an environment variable lets the workflow start the Compose file with
the image built from the pull request. The Compose file then stays usable with a published image.

### Justification

Operators without Kubernetes can run the same image as the chart and configure it with the means Docker offers (R1). A
Compose file in the repository gives those operators a setup that works (R2). Starting it on every pull request catches
a change that breaks a Docker deployment before the change merges (R3).

### Alternatives considered

- **A1. Support token-gate only through the Helm chart.** Operators without Kubernetes would have no supported way to
  run token-gate.

## Consequences

Negative:

- A setting that only Kubernetes can supply, such as one read from the Kubernetes API, cannot be added to token-gate
  (R1).
- Every pull request waits for the workflow of R3, which builds the image and starts the container.

## Open points

- **O1.** How long the workflow of R3 waits for `GET /ready` to return HTTP 200 (`<readiness timeout>`).
  `example-architect` decides. Affects R3.
- **O2.** R3 assumes two things: the workflow starts the image built from the pull request's commit, not a published
  image, and only HTTP 200 from `GET /ready` counts as ready. `example-architect` confirms both or picks another answer,
  such as a published image or any 2xx status. Affects R3.
````

### Message to the user

I wrote ADR-0007 as `Proposed`. O1 (the readiness timeout in R3) and O2 (the assumptions in R3 about which image the job starts and what counts as ready) block acceptance until `example-architect` answers them.

The record does not settle the open question from the meeting, "keep the binary as the entrypoint, or switch to the base entrypoint?". The base image's README and the platform's guide for service images already answer it: keep `/usr/bin/entrypoint.sh` and set the binary as `CMD`. `build/token-gate/Dockerfile` breaks that rule with `ENTRYPOINT ["/usr/local/bin/token-gate"]`. No record or issue gives a reason for that line, and it has been there since the first commit. That makes it a defect, not a decision, so it gets no rule. I suggest opening this issue:

- **Type**: Bug
- **Title**: token-gate image replaces the platform entrypoint, so certificates under `/tmp/cert` are not trusted
- **Body**: The README of `ghcr.io/example/platform-base` says that `/usr/bin/entrypoint.sh` adds every `.crt`, `.cer`, and `.pem` file under `/tmp/cert` to the container's trust store, runs `/app/init.d`, and then runs its arguments. The platform's guide for service images says to keep that entrypoint and set the service's binary as `CMD`. `build/token-gate/Dockerfile` ends with `ENTRYPOINT ["/usr/local/bin/token-gate"]`, which replaces that entrypoint. As a result, a private CA mounted under `/tmp/cert` is never trusted. `build/token-admin/Dockerfile` already follows the contract with `CMD ["token-admin"]`. Fix: remove the `ENTRYPOINT` line and end the Dockerfile with `CMD ["/usr/local/bin/token-gate"]`. The chart runs the Pod with a read-only root file system, so it also needs `emptyDir` volumes at `/etc/ssl/certs` and `/usr/local/share/ca-certificates`, where the entrypoint writes. Also check that the chart sets no `command` for the container, because `command` would replace the entrypoint again.

If replacing the entrypoint was deliberate, tell me why. It then becomes a decision, and I'll add a rule for it.

I tagged R1 with `server` on the assumption that configuration loading lives in `internal/server`. I couldn't read the code to check that.

## Request 2

### File: docs/adr/0007-refuse-tokens-with-alg-none-or-an-hmac-algorithm.md

````markdown
# Refuse tokens whose algorithm is `none` or an HMAC algorithm

## Status

Proposed

### Owner

`example-security-architect`

### Participants and approvers

- Security architect, `example-security-architect`: approves R1 and R2.

## Context

token-gate checks the token of each request before policy evaluation. `internal/verify` verifies a token's signature
with the `jwx` library and passes `jwx` every key that the JWKS of the token's issuer holds.

The `jwx` documentation states two behaviors that matter here. When `jwx` verifies a signature, it refuses a token whose
`alg` is `none`. It accepts a token signed with `HS256`, `HS384`, or `HS512` when the key set holds a symmetric key.
An issuer serves its JWKS to any client that requests it, so anyone who fetches a JWKS with a symmetric key in it can
sign a token that `jwx` accepts with that key.

## Decision

We will refuse every token whose header names the algorithm `none` or an HMAC algorithm, and give each refusal its own
reason code.

### Terms

- **header algorithm**: the value of the `alg` parameter in the protected header of the token of a request.
- **reason code**: the code that token-gate's HTTP 401 response carries to name why it refused the token of a request.

### Rules

#### Refused algorithms

- **R1** (`verify`, `server`). token-gate refuses a request whose header algorithm is `none` with HTTP 401 and the
  reason code `TOKEN_ALG_NONE`. The refusal applies whatever the token's signature part holds and whatever keys the
  issuer's JWKS holds.
- **R2** (`verify`, `server`). token-gate refuses a request whose header algorithm is `HS256`, `HS384`, or `HS512` with
  HTTP 401 and the reason code `TOKEN_ALG_SYMMETRIC`. The refusal applies whatever keys the issuer's JWKS holds.

### Implementation notes

Adds no requirement. Read the header algorithm before signature verification, and map `none` and the three HMAC
algorithms to their reason codes there. Also leave keys whose `kty` is `oct` out of the key set that `internal/verify`
passes to `jwx`. Then a missed check of the header algorithm still cannot verify an HMAC signature.

### Justification

`jwx` already refuses `none` when it verifies a signature, but its error does not tell a token with `alg` `none` apart
from any other failed signature. A reason code of its own lets operators and clients recognize the attempt, and the
refusal stays in place if a later `jwx` release or a change to `internal/verify` alters it (R1). A symmetric key in a
JWKS is known to everyone who fetches the JWKS, so a token signed with it proves nothing about who issued it (R2).

### Alternatives considered

- **A1. Accept HMAC tokens verified with a secret shared between token-gate and each issuer.** Rejected by R2. Every
  holder of the secret, token-gate included, could create tokens for that issuer. Each issuer's secret would also have
  to be distributed to token-gate and rotated there.

## Consequences

Negative:

- A token signed with `HS256`, `HS384`, or `HS512` that a symmetric key in its issuer's JWKS verifies is now refused
  with HTTP 401 and `TOKEN_ALG_SYMMETRIC`, where it was accepted before (R2). An existing installation gets this
  refusal on upgrade, with no setting to turn it off.

## Open points

- **O1.** Whether a header algorithm that differs from `none` only in case, such as `None` or `NONE`, gets
  `TOKEN_ALG_NONE`. The candidate answers are an exact match only, where such a token gets whatever token-gate gives an
  unsupported algorithm, or a case-insensitive match. `example-security-architect` decides. Affects R1.
- **O2.** The record assumes that the reason code goes in the same field of the HTTP 401 response as the codes of
  token-gate's other refusals. `example-security-architect` confirms this, or names the field if token-gate has none
  yet. Affects R1 and R2.
````

### Message to the user

I wrote ADR-0007 as `Proposed`. Two open points block acceptance until `example-security-architect` answers them:

- **O1**: whether `None` and `NONE` also get `TOKEN_ALG_NONE`.
- **O2**: which field of the 401 response carries the reason code. I assumed it's the field where token-gate's other refusals put theirs.

R1 is a rule even though `jwx` already refuses `none`, because the status and the reason code were chosen for this service.

I couldn't read records 0001 to 0006. If one of them gives a token whose signature fails verification a different status or reason code, it decides the same cases as R1 and R2 differently. Since those records are accepted, that rule would need to be replaced in this record. Tell me if such a rule exists and I'll add the replacement.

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

token-gate opens TLS connections as a client, for example for its HTTPS calls to the identity provider. token-gate sets
no minimum TLS version of its own, so the `crypto/tls` client of Go applies its default minimum. The Go documentation of
`tls.Config.MinVersion` says that this default is TLS 1.2, so the client refuses TLS 1.1 and older. RFC 8996 deprecates
TLS 1.0 and TLS 1.1.

## Decision

We will use TLS 1.2 or later for every outgoing TLS connection of token-gate.

### Terms

- **outgoing TLS connection**: a TLS connection in which token-gate is the client, to any host.

### Rules

#### Protocol version

- **R1** (`verify`, `server`). token-gate completes the handshake of an outgoing TLS connection only at TLS 1.2 or
  later. When the server offers no version from TLS 1.2 up, the handshake fails and token-gate sends no request on that
  connection.

### Implementation notes

Adds no requirement. The default of `crypto/tls` meets R1, so a `tls.Config` for an outgoing TLS connection can leave
`MinVersion` unset. A `tls.Config` that sets `MinVersion` can use `tls.VersionTLS12` or `tls.VersionTLS13`. To test the
refusal, run an `httptest` TLS server whose `tls.Config` sets `MaxVersion` to `tls.VersionTLS11`.

### Justification

TLS 1.0 and TLS 1.1 are deprecated by RFC 8996 (R1). The Go default meets R1 today. With R1, the minimum stays a decision
of this service, so a change to the default in a Go release, or a `tls.Config` added to token-gate, cannot lower it
unnoticed.

### Alternatives considered

- **A1. Set `MinVersion` to `tls.VersionTLS10` or `tls.VersionTLS11` for a host that offers nothing newer.** Rejected by
  R1: the connection would use a protocol version that RFC 8996 deprecates.

## Consequences

Negative:

- token-gate cannot connect to an identity provider, or any other host, that offers only TLS 1.1 or older (R1).
````

### Message to the user

I wrote ADR-0007 as `Proposed` with no open points. Once the team signs off, set the status to `Accepted` and add the Date heading with the acceptance date.

R1 is a rule even though Go's `crypto/tls` client already refuses TLS 1.1 and older. The minimum version was a choice the security review made for this service, and the record shouldn't depend on a library default staying the same. Nothing changes for existing installations, because the code already behaves this way.

I tagged R1 with `verify` and `server` on the assumption that outgoing TLS connections, such as JWKS fetches from issuers, are made in `internal/verify` and `internal/server`. I couldn't read the code to check. If other code also opens outgoing TLS connections, its layer should be added to R1. I also couldn't read records 0001 to 0006. If one of them sets a TLS version for these connections, tell me, and I'll handle the overlap in this record.
