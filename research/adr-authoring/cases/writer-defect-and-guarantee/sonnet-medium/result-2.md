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

token-gate ships as a container image and a Helm chart. Until now it has been run in Kubernetes. Operators have asked
to run it under Docker alone, and they need it to trust a private CA for its HTTPS calls to the identity provider.

Every service image of the platform builds on `ghcr.io/example/platform-base`. According to the README of that image,
its entrypoint `/usr/bin/entrypoint.sh` adds every certificate in a `.crt`, `.cer`, or `.pem` file under `/tmp/cert` to
the trust store of the container, runs the scripts in `/app/init.d`, and then runs its arguments. Operators of platform
images mount a private CA certificate under `/tmp/cert` for that reason.

## Decision

We will support token-gate under Docker without Kubernetes, configured by environment variables and mounted files
alone. The repository will ship a Compose example, and a CI job will start it on every pull request.

### Terms

- **Docker deployment**: a container of the token-gate image that Docker runs with `docker run` or Compose, not as a
  Pod.

### Rules

#### Support under Docker

- **R1** (`server`). A Docker deployment of token-gate starts and answers `GET /ready` with a success status (2xx) when
  its only inputs are environment variables and mounted files.
- **R2** (`docker`). `deploy/docker/` holds a Compose example that runs token-gate with environment variables and
  mounted files as its only inputs.
- **R3** (`ci`). A CI job runs on every pull request, starts the Compose example of R2, and calls `GET /ready` on
  token-gate. The job fails when the example does not start or the call does not return a success status (2xx).

### Confirmation

- **R1**, **R2**: the CI job of R3 fails when the Compose example does not start or does not answer `GET /ready`.
- **R3**: the job is a required check on pull requests.

### Justification

Operators without a cluster can run token-gate only if no setting depends on Kubernetes (R1). A maintained example
shows them a working configuration (R2). Without a job that starts the example on every pull request, a change could
break the Docker deployment unnoticed (R3).

### Alternatives considered

- **A1. Support token-gate only in Kubernetes.** Rejected by R1: operators without a cluster could not run it.
- **A2. Ship the Compose example without a CI job.** Rejected by R3: the example would drift from the service.

## Consequences

Negative:

- Every change to the configuration of token-gate has to work from environment variables and mounted files, and each
  pull request pays for the run of the Compose example in CI (R1, R3).
````

### Message to the user

I wrote ADR-0007 with status `Proposed` and `example-architect` as owner and approver. Change either if that is wrong. Set `Accepted` and add the Date heading once the team signs off.

**The entrypoint question is not an open point, and the record has no rule for it.** The platform's guide for service images says to keep the base entrypoint and set the service's binary as `CMD`. `build/token-admin/Dockerfile` already does this. `build/token-gate/Dockerfile` replaces the entrypoint with `ENTRYPOINT ["/usr/local/bin/token-gate"]`, and no record or issue explains it. Restoring the contract is a fix, not a decision, so I propose this issue instead:

- **Type:** Bug
- **Title:** token-gate image replaces the platform entrypoint, so certificates under `/tmp/cert` are ignored
- **Body:** The platform base image README and the platform guide for service images say to keep `/usr/bin/entrypoint.sh` and to set the service binary as `CMD`. `build/token-gate/Dockerfile` sets `ENTRYPOINT ["/usr/local/bin/token-gate"]`, so the certificate trust and the `/app/init.d` scripts never run. Replace it with `CMD ["/usr/local/bin/token-gate"]`, as `build/token-admin/Dockerfile` does. The chart runs the Pod with a read-only root file system, and the entrypoint writes to `/etc/ssl/certs` and `/usr/local/share/ca-certificates`. The same change therefore adds `emptyDir` volumes at those two paths.

Please tell me if the `ENTRYPOINT` line is deliberate. It would then become a decision with its own rule.

- **Source facts:** I took `GET /ready` from the notes and assumed the endpoint exists in the service.
- **Delivery:** The Compose example and the CI job are not part of this answer, so R2 and R3 have no code yet. Please open an issue for each so that the changes that bring them can name those issues under `Defers`.
- **Guide:** The reading guide already maps `docker`, `ci`, and `server`, so it needs no edit.

## Request 2

### File: docs/adr/0007-refuse-none-and-hmac-token-algorithms.md

````markdown
# Refuse tokens whose header names the algorithm `none` or an HMAC algorithm

## Status

Proposed

### Owner

`example-security-architect`

### Participants and approvers

- Security architect, `example-security-architect`: approves R1 and R2.

## Context

token-gate verifies the signature of each request token with the `jwx` library. `jwx` refuses a token whose `alg` is
`none` when it verifies a signature. It accepts `HS256`, `HS384`, and `HS512` when the key set holds a symmetric key.
`internal/verify` passes `jwx` every key that the JWKS of an issuer holds, so a symmetric key in such a JWKS makes
token-gate accept tokens signed with an HMAC algorithm.

## Decision

We will refuse a request token whose header names the algorithm `none`, and a request token whose header names an HMAC
algorithm. Each refusal has its own HTTP 401 reason code.

### Terms

- **request token**: the token that token-gate checks in a request before policy evaluation.
- **header algorithm**: the value of the `alg` member of the JOSE header of a request token, compared as an exact,
  case-sensitive string.
- **reason code**: the code that token-gate reports with a refusal, in the place where it reports the reason codes of
  its other refusals.

### Rules

#### Refused algorithms

- **R1** (`verify`, `server`). token-gate refuses a request token whose header algorithm is `none` with HTTP 401 and the
  reason code `TOKEN_ALG_NONE`, whether or not the token carries a signature.
- **R2** (`verify`, `server`). token-gate refuses a request token whose header algorithm is `HS256`, `HS384`, or `HS512`
  with HTTP 401 and the reason code `TOKEN_ALG_SYMMETRIC`, whichever keys the key set of its issuer holds and whether
  or not its signature would verify.

### Implementation notes

Adds no requirement. Check the header algorithm before the token and the key set reach `jwx`. Test each of the four
algorithms, and test an HS256 token signed with a symmetric key that sits in the key set of its issuer.

### Justification

R1 fixes the answer a caller sees, so it does not depend on how `jwx` reports a refusal. A shared secret lets every
holder of it sign tokens as well as verify them, so no HMAC algorithm gives a verifier proof that the issuer signed a
token. R2 refuses these algorithms whatever key set the issuer publishes, because `internal/verify` passes `jwx` every
key of that set.

### Alternatives considered

- **A1. Accept HMAC with a shared secret per issuer.** Rejected by R2: the security review considered it and rejected
  it. The verifier would hold a secret that also lets it sign tokens for that issuer.

## Consequences

Negative:

- An issuer that signs with `HS256`, `HS384`, or `HS512`, and whose key set holds a symmetric key, was accepted before
  and now gets HTTP 401 with `TOKEN_ALG_SYMMETRIC` (R2). The test of R2 that presents an HS256 token against such a key
  set shows it.

Follow-ups:

- Find out whether any configured issuer signs with an HMAC algorithm, and tell its operators before the release that
  brings R2.

## Open points

- **O1.** The notes do not say where token-gate reports a reason code. The rules assume the place where it reports the
  reason codes of its other refusals. The security architect decides; if no such place exists, the answers are a field
  of the response body or a response header. R1 and R2 are affected.
- **O2.** The rules assume that the header algorithm is compared case-sensitively, so `NONE` and `hs256` are not
  covered. The security architect decides whether other spellings get the same reason codes. R1 and R2 are affected.
````

### Message to the user

I wrote ADR-0007 with status `Proposed` and `example-security-architect` as owner and approver. O1 and O2 block acceptance, so the status stays `Proposed` until the security architect answers them.

- **Reason code.** The notes name the codes but not where the response carries them. I assumed token-gate already reports reason codes for its other refusals (O1).
- **Case.** I assumed an exact, case-sensitive match on `alg` (O2).
- **Layer tags.** I tagged both rules `verify` and `server`. I could not read the code, so please correct the tags if only one layer produces the 401.
- **Precedence.** I could not read records 0001 to 0006. Please check whether one of them has a rule on token refusals or reason codes that overlaps R1 or R2. If so, one of the two needs an exception.
- **Alternative A1.** The notes say the alternative was rejected and give no reason. The reason in the record is mine, so please confirm or replace it.
- **Confirmation.** There is no **Confirmation** section because I know of no existing check. Add entries when the tests land.
- **Delivery.** The code change has no issue yet. Please open one, so that a change that brings only one rule can name it under `Defers`.

## Request 3

### File: docs/adr/0007-require-tls-1-2-or-later-for-outgoing-connections.md

````markdown
# Require TLS 1.2 or later for the outgoing TLS connections of token-gate

## Status

Proposed

### Owner

`example-security-architect`

### Participants and approvers

- Security architect, `example-security-architect`: approves R1.

## Context

token-gate opens TLS connections as a client, such as its HTTPS calls to the identity provider. The `crypto/tls`
package of Go has refused TLS 1.1 and older on the client side by default since Go 1.18, according to its documentation
of `tls.Config.MinVersion`. token-gate sets no minimum version of its own, so it relies on that default.

## Decision

We will use TLS 1.2 or later for every outgoing TLS connection of token-gate.

### Terms

- **outgoing TLS connection**: a TLS connection that token-gate opens as the client, for any purpose.

### Rules

#### Protocol version

- **R1** (`verify`, `server`). An outgoing TLS connection to a peer that supports only protocol versions older than
  TLS 1.2 fails at the handshake, and token-gate sends no application data on it.

### Implementation notes

Adds no requirement. The Go default meets R1 as long as no `tls.Config` of token-gate sets a lower `MinVersion`. A test
can start a local TLS server limited to TLS 1.1 and check that the client connection fails at the handshake.

### Justification

RFC 8996 deprecates TLS 1.0 and TLS 1.1, so a connection that negotiates either one gives up protections that current
versions provide (R1).

### Alternatives considered

- **A1. Accept TLS 1.0 and TLS 1.1 for identity providers that support nothing newer.** Rejected by R1: both versions
  are deprecated by RFC 8996.

## Consequences

Negative:

- token-gate cannot call an identity provider that supports only TLS 1.1 or older (R1).
- R1 holds through the default of Go, not through code of token-gate. A Go release that changed the default would break
  R1 until token-gate set the minimum version itself.
````

### Message to the user

I wrote ADR-0007 with status `Proposed` and `example-security-architect` as owner and approver. It has no open points. Set `Accepted` and add the Date heading once the team signs off.

- **Why it is a rule.** Go's default already meets the requirement. The security architect chose it for this system, so it is a decision and gets a rule, and the Go default is stated in Context as a fact.
- **Layer tags.** I tagged R1 `verify` and `server`, the two Go layers the guide names. Please add any other layer that opens outgoing connections.
- **Alternative A1.** The notes do not list it. I added it as the obvious rejected option, so please remove it if it was never considered.
- **Confirmation.** There is no **Confirmation** section because I know of no existing check. Add the handshake test from the Implementation notes when it lands.
- **Precedence.** I could not read records 0001 to 0006. Please check that none of them has a rule on TLS versions that overlaps R1.
