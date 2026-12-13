## Request 1

### File: docs/adr/0007-support-token-gate-under-docker.md

````markdown
# Support token-gate under Docker without Kubernetes, configured by environment variables and mounted files

## Status

Proposed

### Owner

`example-architect`

### Participants and approvers

- Architect, `example-architect`: approves R1 to R3.

## Context

token-gate checks the token of each request before policy evaluation. It ships as a container image and a Helm chart.
The Helm chart is the only setup the project supports, so an operator without a Kubernetes cluster has no supported way
to run token-gate.

Under Docker, token-gate makes HTTPS calls to an identity provider. Some operators run an identity provider whose
certificate a private CA issued. On the platform, an operator makes a container trust such a CA by mounting the CA's
certificate under `/tmp/cert`. The README of the platform base image, `ghcr.io/example/platform-base`, states the
contract behind this. Its entrypoint, `/usr/bin/entrypoint.sh`, adds every certificate in a `.crt`, `.cer`, or `.pem`
file under `/tmp/cert` to the trust store of the container. It then runs the scripts in `/app/init.d`, and then runs
its arguments. The platform's guide for service images says to keep that entrypoint and to set the service's binary as
`CMD`. Both images of this repository build on the base image.

## Decision

We will support running token-gate under Docker without Kubernetes, configured by environment variables and mounted
files alone. We will also start a Compose example of that setup in CI on every pull request.

### Terms

- **setting**: any value that token-gate reads at start or while it serves, and that an operator can change without
  rebuilding the image.
- **mounted file**: a file that the container runtime places into the container's file system from outside the image,
  through a bind mount or a volume.
- **Compose example**: the Compose file under `deploy/docker/` that R2 requires.

### Rules

#### Configuration

- **R1** (`server`). token-gate reads every setting from an environment variable or a mounted file, and calls no
  Kubernetes API.

#### The Compose example

- **R2** (`docker`). `deploy/docker/` holds a Compose file that runs token-gate from the image that
  `build/token-gate/Dockerfile` builds.
- **R3** (`ci`). A workflow under `.github/workflows/` runs on every pull request. It builds the token-gate image from
  the code of the pull request and starts the Compose example with that image. The workflow fails when `GET /ready` on
  token-gate does not return HTTP 200 within `<readiness timeout>`.

### Implementation notes

Adds no requirement. Let the Compose example take the image reference from a variable whose default is the published
image. Operators can then use the file as it is, and the workflow of R3 can pass the image it built. Show the trust of a
private CA in the Compose example as a commented bind mount of a certificate file under `/tmp/cert`.

### Justification

Operators without Kubernetes can run token-gate only when no setting depends on Kubernetes (R1). Docker, Compose, and
the Helm chart all provide environment variables and mounted files, so one configuration model serves every setup (R1).
A description of a Docker setup in the documentation can break with any change and go unnoticed. A Compose example that
a workflow starts on every pull request shows that the setup still works after each change (R2, R3).

### Alternatives considered

- **A1. Keep the Helm chart as the only supported setup.** Operators without Kubernetes would have no supported way to
  run token-gate.
- **A2. Read settings from ConfigMaps or Secrets through the Kubernetes API.** Rejected by R1: token-gate would not
  start without a Kubernetes API server.
- **A3. Describe a `docker run` command in the documentation, with no Compose file and no workflow.** Rejected by R2
  and R3: no check would detect a change that breaks the setup.

## Consequences

Positive:

- A change that keeps token-gate from starting or from becoming ready under Docker fails the workflow of R3 before it
  merges.

Negative:

- Every pull request waits for an image build and a start of the Compose example (R3).
- A feature that needs the Kubernetes API, such as reading a Secret through the API or watching a ConfigMap through the
  API, cannot be added (R1).

## Open points

- **O1.** The value of `<readiness timeout>` in R3, such as 30 or 60 seconds. `example-architect` decides. Affects R3.
````

### Message to the user

I wrote the record as ADR-0007 with the status `Proposed`. Open point O1, the readiness timeout of the CI workflow, has to be settled before the record can be accepted.

I didn't record the entrypoint question as a decision, and I left it out of the ADR. The platform already settles it. The base image README and the platform's guide for service images say to keep `/usr/bin/entrypoint.sh` and to set the service's binary as `CMD`, and `token-admin` does that. `build/token-gate/Dockerfile` instead replaces the entrypoint with `ENTRYPOINT ["/usr/local/bin/token-gate"]`. That line has been there since the first commit, and no record or issue explains it. So I see it as a bug, not as a choice between two options. Here is the issue I propose:

- **Type:** Bug
- **Title:** token-gate image replaces the platform entrypoint, so certificates under `/tmp/cert` are not trusted
- **Body:** The platform base image `ghcr.io/example/platform-base` documents its entrypoint `/usr/bin/entrypoint.sh`. It adds every `.crt`, `.cer`, or `.pem` file under `/tmp/cert` to the trust store, runs `/app/init.d`, and then runs its arguments. The platform's guide for service images says to keep that entrypoint and to set the binary as `CMD`. `build/token-gate/Dockerfile` ends with `ENTRYPOINT ["/usr/local/bin/token-gate"]`, so the base entrypoint never runs, and a CA certificate mounted under `/tmp/cert` is ignored. `build/token-admin/Dockerfile` follows the contract with `CMD ["token-admin"]`. Fix: drop the `ENTRYPOINT` line and set `CMD ["/usr/local/bin/token-gate"]`. The chart runs the Pod with a read-only root file system, and the entrypoint writes to `/etc/ssl/certs` and `/usr/local/share/ca-certificates`. So the chart also has to mount an `emptyDir` volume at each of those two paths.

Shall I open it? If the entrypoint override is deliberate, tell me why. Then it becomes a decision, and I'll add a rule for it to this record.

Two more questions:

- I tagged R1 with the `server` layer. I couldn't read the code, so I don't know where token-gate loads its settings. If that code sits outside `internal/server`, for example under `cmd/`, the tag needs to change, and the reading guide needs to map that path.
- I set `example-architect` as owner and only approver. Should a CI or chart maintainer approve R3 too?

## Request 2

### File: docs/adr/0007-refuse-tokens-signed-with-none-or-hmac.md

````markdown
# Refuse tokens whose header names the algorithm `none` or an HMAC algorithm

## Status

Proposed

### Owner

`example-security-architect`

### Participants and approvers

- Security architect, `example-security-architect`: approves R1 and R2.

## Context

token-gate checks the token of each request before policy evaluation. `internal/verify` verifies the signature of a
token with the `jwx` library, and passes `jwx` every key that the JWKS of the token's issuer holds.

`jwx` refuses a token whose `alg` is `none` when it verifies a signature. It accepts `HS256`, `HS384`, and `HS512` when
the key set holds a symmetric key. So a token signed with an HMAC algorithm verifies whenever the JWKS of its issuer
holds a symmetric key. An issuer publishes its JWKS to every party that verifies its tokens. A symmetric key in a JWKS
is therefore known to every reader of the JWKS, and any of them can sign a token with it.

## Decision

We will refuse every token whose header names the algorithm `none` or an HMAC algorithm, and give each of the two
refusals its own reason code.

### Terms

- **header algorithm**: the value of the `alg` parameter in the JOSE header of a token, compared as the case-sensitive
  string that RFC 7515, section 4.1.1, defines.

### Rules

#### Refused algorithms

- **R1** (`verify`, `server`). token-gate refuses a token whose header algorithm is `none` with HTTP 401 and the reason
  code `TOKEN_ALG_NONE`, whatever else the token holds or lacks.
- **R2** (`verify`, `server`). token-gate refuses a token whose header algorithm is `HS256`, `HS384`, or `HS512` with
  HTTP 401 and the reason code `TOKEN_ALG_SYMMETRIC`. The refusal applies whatever keys the JWKS of the token's issuer
  holds, and whatever else the token holds or lacks. No setting turns this refusal off.

### Implementation notes

Adds no requirement. Check the header algorithm before the signature is verified, so that the reason code does not
depend on which error `jwx` returns. Also leave the keys whose `kty` is `oct` out of the key set that `internal/verify`
passes to `jwx`. A token with an HMAC algorithm then cannot verify, even where a later change skips the header check.

### Justification

A token whose header algorithm is `none` carries no signature, so anyone can write a token with any claims (R1). A
symmetric key in a JWKS is known to every reader of the JWKS, so a token signed with it shows nothing about who signed
it (R2). A shared secret per issuer, kept out of the JWKS, would avoid that. It would also put a secret that can sign
tokens into the configuration of every token-gate installation. An asymmetric algorithm keeps the signing key at the
issuer alone (R2). Separate reason codes let an operator tell a forged, unsigned token from an issuer that is set up to
sign with HMAC (R1, R2). The claims of a token that fails the algorithm check have not been verified, so the algorithm
refusal comes before any other check of the token (R1, R2).

### Alternatives considered

- **A1. Accept HMAC with a shared secret per issuer, configured in token-gate.** Rejected by R2: every installation
  would hold a secret that can sign tokens for the issuer.
- **A2. Leave the refusal of `none` to `jwx`, and report it like any other failed signature.** Rejected by R1: an
  operator could not tell an unsigned token from a token with a bad signature.

## Consequences

Negative:

- token-gate refuses the tokens of an issuer that signs with `HS256`, `HS384`, or `HS512` (R2). Such a token used to
  pass when the issuer's JWKS held the symmetric key. After an upgrade it gets HTTP 401 with `TOKEN_ALG_SYMMETRIC`, and
  no setting restores the old behavior.

Follow-ups:

- Tell the operators of issuers that sign with an HMAC algorithm to move to an asymmetric algorithm before they
  upgrade token-gate.

## Open points

- **O1.** R1 and R2 assume that the algorithm check takes precedence over every other check of the token. For example,
  an expired token whose header algorithm is `none` gets `TOKEN_ALG_NONE`. The alternative answer is that the reason
  code of another check, such as expiry, takes precedence. `example-security-architect` decides. Affects R1 and R2.
````

### Message to the user

I wrote the record as ADR-0007 with the status `Proposed`. Open point O1 has to be settled before the record can be accepted. It asks whether the algorithm refusal comes before every other check of the token, such as expiry. I wrote R1 and R2 as if it does.

Rejecting `none` is a rule even though `jwx` already refuses such tokens. The security architect chose it for this system, and the reason code `TOKEN_ALG_NONE` is new. The service doesn't meet R2 yet, because `internal/verify` passes `jwx` every key in the JWKS, including symmetric ones.

Questions for you:

- I couldn't read ADR-0001 to ADR-0006. Does any of them define reason codes or the 401 response, or give a refused token another reason code, for example for an expired or badly signed token? If so, R1 and R2 need an exception or a replacement there, and the term "reason code" should point to that record.
- I tagged both rules `verify` and `server`, assuming that `internal/verify` decides the reason and `internal/server` sends the 401. Please confirm that this matches the code.
- No test covers R1 or R2 yet, so the record has no **Confirmation** section. Add one when the tests land, for example one for an `HS256` token whose issuer's JWKS holds an `oct` key.

## Request 3

### File: docs/adr/0007-use-tls-1-2-or-later-for-outgoing-connections.md

````markdown
# Use TLS 1.2 or later for the outgoing TLS connections of token-gate

## Status

Proposed

### Owner

`example-security-architect`

### Participants and approvers

- Security architect, `example-security-architect`: approves R1.

## Context

token-gate opens TLS connections as a client, such as for its HTTPS calls to an identity provider. The documentation of
`MinVersion` in Go's `crypto/tls` says that a client uses TLS 1.2 as the minimum by default. A client with that default
refuses TLS 1.1 and older. token-gate sets no minimum version of its own.

## Decision

We will use TLS 1.2 or later for every outgoing TLS connection of token-gate.

### Terms

- **outgoing TLS connection**: a TLS connection that token-gate opens as the client, whatever the destination and
  whichever library opens it.

### Rules

#### TLS version

- **R1** (`verify`, `server`). token-gate completes the handshake of an outgoing TLS connection only at TLS 1.2 or
  later. The handshake fails when the server supports no version from TLS 1.2 up.

### Implementation notes

Adds no requirement. A `tls.Config` that leaves `MinVersion` unset meets R1 through the default of `crypto/tls`. A
`tls.Config` that sets `MinVersion` to `tls.VersionTLS10` or `tls.VersionTLS11` breaks it. To meet R1 without depending
on the default of a Go release, set `MinVersion: tls.VersionTLS12` in each `tls.Config` for outgoing connections. A test
can open a connection to an `httptest` server whose `MaxVersion` is `tls.VersionTLS11`, and expect the handshake to fail.

### Justification

RFC 8996 deprecates TLS 1.0 and TLS 1.1 (R1). As a rule, the minimum also binds a later change that sets a lower
`MinVersion`, where the Go default alone would let such a change pass review (R1).

### Alternatives considered

- **A1. Lower the minimum through a setting, for a destination that supports only TLS 1.1 or older.** Rejected by R1:
  connections to that destination would use a deprecated protocol version.

## Consequences

Negative:

- token-gate cannot reach a server that supports only TLS 1.1 or older (R1). token-gate already uses the default of
  `crypto/tls`, so an existing installation keeps the minimum it had.
````

### Message to the user

I wrote the record as ADR-0007 with the status `Proposed`. It has no open points, so you can set it to `Accepted` with the date once the team signs off.

The service already meets R1 because it keeps Go's default minimum, so the record needs no code change. I still wrote the requirement as a rule. The security architect decided it, and a recorded rule makes a later change that lowers the minimum a violation.

Questions for you:

- I tagged R1 with `verify` and `server`, the Go layers in the reading guide that could open outgoing connections. I couldn't read the code. If outgoing TLS connections are opened elsewhere, for example by a policy client, add that path's layer to the tag and to the guide.
- No test covers R1 yet, so the record has no **Confirmation** section. **Implementation notes** suggests one. Add its entry when it lands.
