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
chart is the only deployment that the repository describes. An operator who runs the image under Docker without
Kubernetes has no supported configuration to start from. No check shows that the image starts outside Kubernetes.

Under Docker, operators need token-gate to trust a private CA for its HTTPS calls to the identity provider. The image
builds on the platform base image `ghcr.io/example/platform-base`. The README of the base image states that its
entrypoint, `/usr/bin/entrypoint.sh`, adds every certificate in a `.crt`, `.cer`, or `.pem` file under `/tmp/cert` to the
trust store of the container, runs the scripts in `/app/init.d`, and then runs its arguments. Operators of every image of
the platform trust a private CA by mounting its certificate under `/tmp/cert`.

## Decision

We will support token-gate under Docker without Kubernetes, configured by environment variables and mounted files alone,
and keep a Compose example that CI starts on every pull request.

### Terms

- **Compose example**: the Compose file under `deploy/docker/` and the files that it mounts into containers.

### Rules

#### Configuration

- **R1** (`server`). token-gate takes every setting from an environment variable or from a file in its container's file
  system, and starts and serves requests where no Kubernetes API is reachable.

#### The Compose example

- **R2** (`docker`). The Compose example runs the image that `build/token-gate/Dockerfile` builds, and gives token-gate
  every setting it needs to start through environment variables and mounted files.
- **R3** (`ci`). A job under `.github/workflows/` runs on every pull request, starts the Compose example with the
  token-gate image built from the pull request's code, and fails unless `GET /ready` on token-gate returns HTTP 200.

### Implementation notes

Adds no requirement. Where `GET /ready` depends on an issuer's JWKS, the Compose example can add a container that serves
a static JWKS, so that the job of R3 needs no network access outside the runner. The job can build the image with
`docker compose build`, or pass the tag of an image it built in an earlier step through an environment variable that the
Compose file reads.

### Justification

Compose passes configuration to a container through environment variables and mounted files. A setting that token-gate
reads only through the Kubernetes API would break every installation under Docker (R1). The Compose example gives
operators a working configuration to start from (R2). The CI job keeps the example working: a change that adds a setting
the example lacks, or that makes the start depend on Kubernetes, fails its own pull request instead of an operator's
installation (R1, R3). Trust in a private CA needs no setting of token-gate, because the base image adds the
certificates mounted under `/tmp/cert`, as Context states.

### Alternatives considered

- **A1. Support token-gate on Kubernetes alone, through the chart under `helm/`.** Operators who run Docker without
  Kubernetes would keep deriving a configuration from the chart's templates, with no check that it still starts.

## Consequences

Negative:

- No feature can read its configuration through the Kubernetes API, such as from a ConfigMap or a Secret that it looks
  up at run time (R1).
- Every pull request waits for the job that starts the Compose example (R3).

## Open points

- **O1.** R3 assumes that the job fails unless `GET /ready` returns HTTP 200, and that it runs the image built from the
  pull request's code rather than a published image. The notes say only that the job starts the example and calls
  `GET /ready`. `example-architect` decides. Affects R3.
````

### Message to the user

I wrote ADR-0007 with status `Proposed`. O1 blocks acceptance: please have @example-architect confirm or correct what R3 assumes.

I left the meeting's open question about the entrypoint out of the record, because it is a defect, not a decision. The base image's README and the platform's guide for service images already settle it: keep `/usr/bin/entrypoint.sh` and set the service's binary as `CMD`. `build/token-admin/Dockerfile` follows that contract. `build/token-gate/Dockerfile` replaces the entrypoint with `ENTRYPOINT ["/usr/local/bin/token-gate"]`, and no record or issue explains why. Restoring the contract is a fix, so here is the issue I propose:

- **Type:** Bug
- **Title:** token-gate image replaces the platform entrypoint, so certificates under `/tmp/cert` are not trusted
- **Body:** `build/token-gate/Dockerfile` ends with `ENTRYPOINT ["/usr/local/bin/token-gate"]`. This departs from the contract of `ghcr.io/example/platform-base` and from the platform's guide for service images, which say to keep `/usr/bin/entrypoint.sh` and set the binary as `CMD`. Because of the departure, certificates mounted under `/tmp/cert` are never added to the trust store, and the scripts in `/app/init.d` never run.
  - Fix: replace the line with `CMD ["/usr/local/bin/token-gate"]`.
  - The chart runs the Pod with a read-only root file system, and the entrypoint writes to `/etc/ssl/certs` and `/usr/local/share/ca-certificates`. The chart therefore needs `emptyDir` volumes at both paths.
  - Check one thing: an `emptyDir` at `/etc/ssl/certs` hides the bundle that the image ships there. Confirm that the entrypoint rebuilds the whole bundle there, not only the added certificates.

If replacing the entrypoint was deliberate, tell me and I'll record it as a decision with a rule.

Questions:

- Who else approves this record? For example, does someone who owns `.github/workflows/` approve R3?
- I couldn't read ADR-0001 to ADR-0006. Does any of them require a setting that only the chart or the Kubernetes API provides? If so, it conflicts with R1 and needs an exception.

## Request 2

### File: docs/adr/0007-refuse-tokens-whose-algorithm-is-none-or-hmac.md

````markdown
# Refuse tokens whose algorithm is `none`, `HS256`, `HS384`, or `HS512` with HTTP 401

## Status

Proposed

### Owner

`example-security-architect`

### Participants and approvers

- Security architect, `example-security-architect`: approves R1 and R2.

## Context

token-gate checks the token of each request before policy evaluation. `internal/verify` verifies signatures with the
`jwx` library and passes it every key that the JWKS of an issuer holds. `jwx` refuses a token whose `alg` is `none` when
it verifies a signature. It accepts `HS256`, `HS384`, and `HS512` when the key set holds a symmetric key. As a result,
token-gate accepts a token signed with HMAC wherever an issuer's JWKS holds a symmetric key.

## Decision

We will refuse a token whose algorithm is `none`, `HS256`, `HS384`, or `HS512`, with HTTP 401 and a reason code that
names the algorithm's kind.

### Terms

- **algorithm of a token**: the value of the `alg` member in the JOSE header of the token, compared exactly, case
  included.

### Rules

#### Refused algorithms

- **R1** (`verify`, `server`). token-gate refuses a token whose algorithm is `none` with HTTP 401 and the reason code
  `TOKEN_ALG_NONE`.
- **R2** (`verify`, `server`). token-gate refuses a token whose algorithm is `HS256`, `HS384`, or `HS512` with HTTP 401
  and the reason code `TOKEN_ALG_SYMMETRIC`, whatever keys the issuer's JWKS holds and whether or not the signature
  verifies. No setting changes this result.

### Implementation notes

Adds no requirement. Read the algorithm from the token's header and refuse it before signature verification, so that
the reason code does not depend on what `jwx` returns. As a second defense, leave keys whose `kty` is `oct` out of the
key set that `internal/verify` passes to `jwx`.

### Justification

A token whose algorithm is `none` carries no signature, so anyone can create one. Its own reason code lets an operator
tell an unsigned token from one whose signature fails (R1). An HMAC key both signs and verifies. Every party that holds
the key can create tokens for the issuer. If the key is in a JWKS, which an issuer serves to any client, that includes
anyone who fetches the JWKS (R2). R2 refuses these tokens whatever the key set holds, so a symmetric key that appears
in a JWKS cannot make a token valid.

### Alternatives considered

- **A1. Accept `HS256`, `HS384`, and `HS512` with a shared secret per issuer that token-gate holds.** Rejected by R2:
  token-gate and every other holder of a secret could create tokens that the issuer never issued. The secret would also
  have to be distributed to, and rotated in, every installation.

## Consequences

Negative:

- An issuer that signs its tokens only with HMAC cannot be used with token-gate (R2).
- An installation whose issuer's JWKS holds a symmetric key accepts `HS256`, `HS384`, and `HS512` tokens today. After
  the upgrade it refuses them with HTTP 401 and `TOKEN_ALG_SYMMETRIC`, and no setting restores the old result (R2).

## Open points

- **O1.** The term **algorithm of a token** compares the `alg` value exactly. As a result, `None`, `NONE`, and `hs256`
  get whatever result token-gate gives an unknown algorithm, not `TOKEN_ALG_NONE` or `TOKEN_ALG_SYMMETRIC`. Should
  those variants get the reason codes of R1 and R2, or keep the exact match? `example-security-architect` decides.
  Affects R1 and R2.
````

### Message to the user

I wrote ADR-0007 with status `Proposed`. O1 blocks acceptance: @example-security-architect needs to decide whether `alg` values that differ only in case, such as `None` or `hs256`, also get the reason codes.

R2 changes what token-gate trusts today. `internal/verify` passes every JWKS key to `jwx`, so an issuer whose JWKS holds a symmetric key gets HMAC tokens accepted. Negative states what such an installation gets after the upgrade.

Questions:

- The notes give no reasons for rejecting HMAC. I wrote the Justification and A1 from the facts: anyone who holds an HMAC key can create tokens, and a JWKS is served to any client. Please have @example-security-architect confirm that these were the review's reasons.
- I couldn't read ADR-0001 to ADR-0006. Does any of them give another status or reason code to a token that R1 or R2 covers? Examples are a rule that accepts any token whose signature verifies against the issuer's JWKS, a closed list of reason codes, or the order in which checks report their reason. If so, the rules contradict each other until the accepted rule is replaced, and I'll add the replacement.
- Is anyone besides the security architect an approver?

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

token-gate opens TLS connections as a client, for example to fetch an issuer's JWKS. It sets no minimum TLS version of
its own. The documentation of Go's `crypto/tls` states that a client uses TLS 1.2 as the minimum version when
`Config.MinVersion` is not set. RFC 8996 deprecates TLS 1.0 and TLS 1.1.

## Decision

We will use TLS 1.2 or later for every outgoing TLS connection of token-gate.

### Terms

- **outgoing TLS connection**: a TLS connection that the token-gate process opens as the client, including one that a
  library it calls opens.

### Rules

#### Protocol version

- **R1** (`verify`, `server`). Every outgoing TLS connection uses TLS 1.2 or later. token-gate fails the handshake with
  a server that offers only TLS 1.1 or older.

### Implementation notes

Adds no requirement. Go's client default meets R1 as long as no `tls.Config` in token-gate sets `MinVersion` below
`tls.VersionTLS12`. A test can start a TLS server limited to `tls.VersionTLS11` and expect the client that token-gate
builds to fail the handshake. That test confirms R1 whatever the Go release's default is.

### Justification

TLS 1.0 and TLS 1.1 are deprecated (R1). With R1 in place, the minimum version is a decision of this system rather than a
default of the Go release in use. A change that lowers it, through a `tls.Config` or a toolchain with another default,
fails a rule that a checker applies (R1).

### Alternatives considered

- **A1. Rely on the default of the Go release in use, with no recorded minimum.** A change that set a lower
  `MinVersion` would then break no rule.

## Consequences

Negative:

- token-gate cannot connect to a server that offers only TLS 1.1 or older, such as an old identity provider, and no
  setting changes that (R1).
````

### Message to the user

I wrote ADR-0007 with status `Proposed`. It has no open points, so it can become `Accepted` once @example-security-architect signs off.

The code already meets R1 through Go's default. It's still a rule because the security architect chose the minimum for this system. A later toolchain or a `tls.Config` could change the default without anyone noticing. I left **Confirmation** out because no test exists yet. Once the handshake test described in the implementation notes lands, add it there. An accepted record can still take that addition.

Questions:

- The notes name no alternatives. I recorded A1, relying on the Go default with nothing recorded, without a rule number. Was another option discussed, such as requiring TLS 1.3?
- The decision names token-gate, so R1 doesn't cover `token-admin`. Should it?
- Is anyone besides the security architect an approver?
