## Request 1

### File: docs/adr/0007-support-token-gate-under-docker-without-kubernetes.md

````markdown
# Support token-gate under Docker without Kubernetes, with a Compose example that CI starts on every pull request

## Status

Proposed

### Owner

`example-architect`

### Participants and approvers

- Architect, `example-architect`: approves R1 to R3.

## Context

token-gate checks the token of each request before policy evaluation. It ships as a container image and a Helm chart.
Operators who run it under Docker without Kubernetes have no supported setup.

Under Docker, operators need to trust a private CA for the HTTPS calls from token-gate to the identity provider. The
platform's images take the CA certificate from a file under `/tmp/cert`. The README of the base image
`ghcr.io/example/platform-base` states that its entrypoint adds every certificate in a `.crt`, `.cer`, or `.pem` file
under `/tmp/cert` to the trust store of the container.

## Decision

We will support token-gate under Docker without Kubernetes, configured by environment variables and mounted files alone.
We will ship a Compose example under `deploy/docker/`, and CI will start it on every pull request.

### Terms

- **Compose example**: the Compose file under `deploy/docker/` that R2 requires.

### Rules

#### Running under Docker

- **R1** (`server`). token-gate takes all of its configuration from environment variables and files, and it starts and
  serves requests with no access to the Kubernetes API.
- **R2** (`docker`). `deploy/docker/` holds a Compose file that starts token-gate with its configuration given by
  environment variables and mounted files alone.

#### Checking the Compose example

- **R3** (`ci`). A workflow under `.github/workflows/` runs a job on every pull request. The job starts the Compose
  example, calls `GET /ready` on token-gate, and fails when the response is not HTTP 200.

### Confirmation

- **R1**: the CI job of R3 starts token-gate with the Compose example, which gives no access to a Kubernetes API.
- **R2**: the CI job of R3 fails when the Compose example is missing or does not start.
- **R3**: the job runs on every pull request, and a pull request whose Compose example does not answer `GET /ready` with
  HTTP 200 fails it.

### Implementation notes

Adds no requirement. The job can retry `GET /ready` for a short time after `docker compose up`, because the container
needs time to start. The Compose example can mount a CA certificate under `/tmp/cert` to show operators where it goes.

### Justification

Configuration by environment variables and mounted files is all that Docker offers without Kubernetes (R1, R2). A job
that starts the Compose example on every pull request shows a change that breaks the Docker setup in that pull request
(R3).

### Alternatives considered

- **A1. Support token-gate only through the Helm chart.** Operators who run Docker without Kubernetes would have no
  supported setup.

## Consequences

Positive:

- A change that breaks startup under Docker fails the pull request that makes it.

Negative:

- Every pull request pays for a Compose start in CI (R3).

## Open points

- **O1.** The notes say that CI "calls `GET /ready`" and do not name the expected response. R3 assumes HTTP 200. The
  architect, `example-architect`, decides whether another status counts as ready. This affects R3.
````

### Message to the user

I wrote ADR-0007 as `Proposed`, with `example-architect` as owner. Please confirm the owner. Open point O1 blocks acceptance: R3 assumes that `GET /ready` returns HTTP 200, and the notes don't say so. The notes gave no rejected options or reasons. A1 and the Justification are my reading, so please confirm them.

The open question about the entrypoint is a defect, not a decision, so the record has no rule for it:

- The base image README and the platform's guide for service images say to keep `/usr/bin/entrypoint.sh` and set the binary as `CMD`.
- `build/token-admin/Dockerfile` does this with `CMD ["token-admin"]`.
- `build/token-gate/Dockerfile` ends with `ENTRYPOINT ["/usr/local/bin/token-gate"]`. It has done so since its first commit, and no record or issue gives a reason.

Restoring the entrypoint is a fix. I found no issue for it in the facts I have, so please open this one, or tell me which issue already reports it:

- **Type:** Bug
- **Title:** token-gate image replaces the platform entrypoint, so certificates under `/tmp/cert` are ignored
- **Contract:** the base image README (the entrypoint adds the certificates under `/tmp/cert` and runs the scripts in `/app/init.d`) and the platform guide for service images (keep the entrypoint, set the binary as `CMD`).
- **Fix:** end `build/token-gate/Dockerfile` with `CMD ["/usr/local/bin/token-gate"]` and remove the `ENTRYPOINT`. The chart also needs `emptyDir` volumes at `/etc/ssl/certs` and `/usr/local/share/ca-certificates`, because the Pod has a read-only root file system and the entrypoint writes to both paths.

The README guide needs no change, because the layers `docker`, `ci`, and `server` already exist. Changes under those paths owe the trailers, for example `Implements: ADR-0007 R1, R2, R3`.

## Request 2

### File: docs/adr/0007-refuse-tokens-with-the-none-or-an-hmac-algorithm.md

````markdown
# Refuse tokens whose header names the algorithm none or an HMAC algorithm

## Status

Proposed

### Owner

`example-security-architect`

### Participants and approvers

- Security architect, `example-security-architect`: approves R1 and R2.

## Context

token-gate checks the token of each request before policy evaluation. `internal/verify` verifies signatures with the
`jwx` library.

When `jwx` verifies a signature, it refuses a token whose `alg` is `none`. It accepts `HS256`, `HS384`, and `HS512`
when the key set holds a symmetric key. `internal/verify` passes it every key that the JWKS of an issuer holds, so a
symmetric key in a JWKS can verify a token that names an HMAC algorithm.

## Decision

We will refuse a token whose header names the algorithm `none` with HTTP 401 and the reason code `TOKEN_ALG_NONE`. We
will refuse a token whose header names `HS256`, `HS384`, or `HS512` with HTTP 401 and the reason code
`TOKEN_ALG_SYMMETRIC`.

### Rules

#### Refused algorithms

- **R1** (`verify`, `server`). When the header of a token names the algorithm `none`, token-gate refuses the token with
  HTTP 401 and the reason code `TOKEN_ALG_NONE`.
- **R2** (`verify`, `server`). When the header of a token names `HS256`, `HS384`, or `HS512`, token-gate refuses the
  token with HTTP 401 and the reason code `TOKEN_ALG_SYMMETRIC`, whatever keys the JWKS of the issuer holds.

### Implementation notes

Adds no requirement. Read the `alg` of the header before the token reaches `jwx`. `jwx` already refuses `none`, but a
refusal by the library carries no reason code. For HMAC the check has to come first, because `jwx` would otherwise
verify the token with a symmetric key from the JWKS. A test per algorithm of R1 and R2 covers each case, including an
issuer whose JWKS holds a symmetric key.

### Justification

A refusal of `none` that rests on `jwx` alone ties a security property to a library (R1). `internal/verify` passes every
key of a JWKS to `jwx`, so a symmetric key in a JWKS would otherwise make HMAC tokens valid (R2). Distinct reason codes
tell a client why the token was refused (R1, R2).

### Alternatives considered

- **A1. Accept HMAC with a shared secret per issuer.** Rejected by R2. A verifier that holds a shared secret can also
  sign tokens that it then accepts.

## Consequences

Negative:

- A token signed with `HS256`, `HS384`, or `HS512` gets HTTP 401 (R2), also from an issuer whose JWKS holds a symmetric
  key that `jwx` would have used to verify it. An issuer that signs with HMAC cannot be used with token-gate.

## Open points

- **O1.** The notes name the reason codes and do not say how the response carries them, for example in a header or a
  body field. If an earlier record or the code already fixes this for reason codes, R1 and R2 follow it. Otherwise
  `example-security-architect` decides it, and the answer adds a rule to this record.
````

### Message to the user

I wrote this as `Proposed`, with `example-security-architect` as owner. Please confirm the owner. Set `Accepted` and add the Date heading once the team signs off and O1 is closed.

- **O1 (open point):** how does the response carry the reason code?
- **A1 reason:** the notes record the rejection of shared-secret HMAC and no reason. The sentence in A1 is mine, so please replace it with the review's reason.
- **Precedence:** I had no content for records 0001 to 0006. Please check them for rules on 401 results or on the order of refusals, such as an invalid signature or an unknown issuer. If a token can meet two refusals, one rule has to say which reason code wins.
- **Layer tags:** I tagged R1 and R2 with `verify` and `server` without reading the code. Please adjust them if the 401 response is built in one package only.
- **Trailers:** a change under these paths owes `Implements: ADR-0007 R1, R2`.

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

The `crypto/tls` client of Go refuses TLS 1.1 and older by default, according to its documentation. token-gate sets no
minimum version of its own, so its outgoing connections get that default.

## Decision

We will use TLS 1.2 or later for every outgoing TLS connection of token-gate.

### Terms

- **outgoing TLS connection**: a TLS connection that token-gate opens as the client, to any host.

### Rules

#### TLS version

- **R1** (`verify`, `server`). An outgoing TLS connection negotiates TLS 1.2 or later. The handshake fails with a
  server that offers only an older version.

### Implementation notes

Adds no requirement. The default of `crypto/tls` meets R1, so the code needs no change today. Setting `MinVersion` to
`tls.VersionTLS12` on each client configuration keeps R1 true if the default of a later Go release changes. A test can
start a local TLS server with `MaxVersion` set to `tls.VersionTLS11` and check that the client fails the handshake.

### Justification

A record fixes the minimum version as a decision of the security review. A library default can change with a Go
release, and the decision should not change with it (R1).

### Alternatives considered

- **A1. Leave the minimum version to the `crypto/tls` default and record no decision.** The default belongs to the
  library, and a Go upgrade can change it.

## Consequences

Positive:

- A Go upgrade that lowers the default minimum version breaks R1 in a test, not unnoticed in production.

Negative:

- token-gate cannot reach an identity provider or any other host that offers only TLS 1.1 or older (R1). It behaves
  this way today, so the record changes no answer.
````

### Message to the user

I wrote this as `Proposed`, with `example-security-architect` as owner. Please confirm the owner. There are no open points, so you can set `Accepted` and add the Date heading once the team signs off.

- **Rule:** I kept R1 as a rule even though the Go default already meets it. The security architect chose the minimum, and a rule stops a Go upgrade from changing it silently.
- **Alternatives and Justification:** the notes named no rejected option. A1 and the Justification are my reading, so please confirm them or give the review's reasons. If the review considered TLS 1.3 only, add it as another alternative.
- **Layer tags:** I tagged R1 with `verify` and `server` without reading the code. Please add the layer of any other package that opens an outgoing connection.
- **Trailers:** because the code already meets R1 and the record asks for no code change, no change owes `Implements`. A change that adds the explicit `MinVersion` or the test would carry `Implements: ADR-0007 R1`.
