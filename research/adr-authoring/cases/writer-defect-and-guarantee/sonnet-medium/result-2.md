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

token-gate checks the token of each request before policy evaluation. It ships as a container image and a Helm chart.
Operators also want to run it under Docker without Kubernetes.

Under Docker, operators need to trust a private CA for the HTTPS calls from token-gate to the identity provider. The
README of the platform base image, `ghcr.io/example/platform-base`, states that the base entrypoint,
`/usr/bin/entrypoint.sh`, adds every certificate in a `.crt`, `.cer`, or `.pem` file under `/tmp/cert` to the trust
store of the container. Operators mount the certificate of their CA there, as for every image of the platform.

## Decision

We will support token-gate under Docker without Kubernetes, configured by environment variables and mounted files alone.
We will ship a Compose example for it, and a CI job will start that example on every pull request.

### Terms

- **Docker deployment**: a container of the token-gate image that Docker or Docker Compose starts, with no Kubernetes
  cluster or Kubernetes API involved.
- **Compose example**: the Compose file under `deploy/docker/` that R2 requires.

### Rules

#### Docker deployment

- **R1** (`server`, `docker`). In a Docker deployment, token-gate starts and serves requests with every setting it needs
  given by an environment variable or a mounted file, and without access to a Kubernetes API.
- **R2** (`docker`). `deploy/docker/` holds a Compose example that starts the token-gate image as a Docker deployment.

#### Continuous integration

- **R3** (`ci`). A CI job runs on every pull request. It starts the Compose example, calls `GET /ready`, and fails where
  the response is not HTTP 200.

### Confirmation

- **R1**: the CI job of R3 starts token-gate from the Compose example, which has no Kubernetes API, and the readiness
  call shows that it serves.

### Implementation notes

Adds no requirement. Put every setting of the Compose example into `environment:` entries and mounted files, so that
the example doubles as the list of what an operator configures.

### Justification

A Compose example that CI starts on every pull request stays working (R2, R3). A change that makes token-gate need
Kubernetes to start then fails the job instead of reaching an operator (R1, R3).

## Consequences

Negative:

- A setting that only the chart can supply cannot be the sole way to configure token-gate, because a Docker deployment
  has no chart (R1).
- Every pull request pays for one Compose start (R3).

## Open points

- **O1.** R3 assumes that a ready token-gate answers `GET /ready` with HTTP 200. The architect decides whether the job
  accepts any 2xx status instead. This affects R3.
````

### Message to the user

I wrote `docs/adr/0007-support-token-gate-under-docker-without-kubernetes.md` as `Proposed`. I assumed that the owner is `example-architect`, who is also the only approver. The record has one open point, O1. I assumed that `/ready` answers HTTP 200, and R3 needs the architect to confirm that. The status stays `Proposed` until then.

**Entrypoint question.** I did not turn the open question into a rule or an open point, because the platform already settles it. The base image README and the platform guide say to keep the base entrypoint and set the service binary as `CMD`. `build/token-admin/Dockerfile` already does that with `CMD ["token-admin"]`. `build/token-gate/Dockerfile` ends with `ENTRYPOINT ["/usr/local/bin/token-gate"]` and no recorded reason, so it departs from that contract. Restoring the contract is a fix, not a decision. The `/tmp/cert` behavior is a guarantee of the base image, so the record states it in Context as a fact and gives it no rule.

I propose this issue:

- **Type:** Bug
- **Title:** token-gate image replaces the platform entrypoint, so certificates under `/tmp/cert` are not trusted
- **Contract it departs from:** the README of `ghcr.io/example/platform-base` and the platform guide for service images. Both say to keep `/usr/bin/entrypoint.sh` and set the binary as `CMD`.
- **Fix:**
  - In `build/token-gate/Dockerfile`, replace the `ENTRYPOINT` with a `CMD` that starts token-gate.
  - In the chart, add `emptyDir` volumes at `/etc/ssl/certs` and `/usr/local/share/ca-certificates`. The entrypoint writes there and the root file system is read-only.
  - Check that the chart's `args` still reach the binary. Under `CMD` they would replace it.

Until that issue is fixed, a private CA mounted under `/tmp/cert` is not trusted by the token-gate image.

A change under `deploy/docker/` or `.github/workflows/` should end its commit message and pull request description with `Implements: ADR-0007 R2, R3`. R1 needs the code in `server` to meet it, so claim it with the change that does.

## Request 2

### File: docs/adr/0007-refuse-none-and-hmac-token-algorithms.md

````markdown
# Refuse tokens whose algorithm is `none` or an HMAC algorithm

## Status

Proposed

### Owner

`example-security-architect`

### Participants and approvers

- Security architect, `example-security-architect`: approves R1 and R2.

## Context

token-gate checks the signature of a token with the `jwx` library. `internal/verify` passes `jwx` every key that the
JWKS of the token's issuer holds.

`jwx` refuses a token whose `alg` is `none` when it verifies a signature. It accepts `HS256`, `HS384`, and `HS512` when
the key set holds a symmetric key. A JWKS of an issuer that holds a symmetric key therefore makes token-gate accept
tokens signed with that shared secret.

## Decision

We will refuse a token whose header names the algorithm `none`, with HTTP 401 and the reason code `TOKEN_ALG_NONE`. We
will refuse a token signed with `HS256`, `HS384`, or `HS512`, with HTTP 401 and the reason code `TOKEN_ALG_SYMMETRIC`.

### Terms

- **header algorithm**: the value of the `alg` field in the header of a token.
- **symmetric algorithm**: `HS256`, `HS384`, or `HS512`.

### Rules

#### Refused algorithms

- **R1** (`verify`, `server`). token-gate refuses a token whose header algorithm is `none` with HTTP 401 and the reason
  code `TOKEN_ALG_NONE`.
- **R2** (`verify`, `server`). token-gate refuses a token whose header algorithm is a symmetric algorithm with HTTP 401
  and the reason code `TOKEN_ALG_SYMMETRIC`, whatever keys the JWKS of the token's issuer holds.

### Implementation notes

Adds no requirement. Read the header algorithm before the key set is built or a signature is verified, so that neither
the library's behavior nor the content of a JWKS decides the answer.

### Justification

The reason codes tell a client why its token was refused, and they stay the same if the library's behavior changes (R1).
The library accepts a symmetric algorithm whenever the key set holds a symmetric key, and the key set comes from the
issuer's JWKS. R2 therefore has to hold whatever that JWKS holds.

### Alternatives considered

- **A1. Accept `HS256`, `HS384`, and `HS512` with a shared secret per issuer.** Rejected by R2. The security review
  considered it and rejected it.

## Consequences

Negative:

- A token signed with a symmetric algorithm that was accepted before now gets HTTP 401. This affects every issuer that
  signs with `HS256`, `HS384`, or `HS512` and whose JWKS holds the shared secret (R2).

## Open points

- **O1.** R1 and R2 assume that the header algorithm is compared exactly as spelled, so `None` or `hs256` is not covered.
  The security architect decides whether other capitalizations count as `none` or as a symmetric algorithm. This affects
  R1 and R2.
````

### Message to the user

I wrote `docs/adr/0007-refuse-none-and-hmac-token-algorithms.md` as `Proposed`. I assumed that the owner is `example-security-architect`, who is also the only approver. Open point O1 blocks acceptance.

- **Rule for `none`.** `jwx` already refuses `none` when it verifies a signature. I kept R1 as a rule, because the reason code `TOKEN_ALG_NONE` and the HTTP 401 are decisions of this record.
- **Rule for HMAC.** R2 is a real change. `jwx` accepts HMAC when the key set holds a symmetric key, and `internal/verify` passes it every key of the JWKS.
- **Alternative A1.** The notes say that accepting HMAC with a shared secret per issuer was rejected, but they give no reason. A1 says only that. Send me the reason if you want it recorded.
- **Layer tags.** I tagged both rules `verify` and `server`, because I could not see which of them produces the 401. Correct the tags if only one does.
- **Checks.** I left out **Confirmation**, because no test is named yet. Suggested tests are one token with `alg` `none` and one for each of the three HMAC algorithms, with a JWKS that holds a symmetric key.
- **Trailers.** A change in `internal/verify` or `internal/server` that brings these rules should end its commit message and pull request description with `Implements: ADR-0007 R1, R2`.
- **Existing records.** No existing record decides the same case, so no exception is needed.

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

token-gate opens TLS connections as a client, for example for the HTTPS calls to an identity provider. The Go
`crypto/tls` client refuses TLS 1.1 and older by default, and token-gate sets no minimum version of its own.

## Decision

We will require TLS 1.2 or later for every outgoing TLS connection of token-gate.

### Terms

- **outgoing TLS connection**: a TLS connection that the token-gate process opens as the client, to any host.

### Rules

#### Protocol version

- **R1** (`verify`, `server`). An outgoing TLS connection negotiates TLS 1.2 or later, and the handshake fails where the
  peer offers only TLS 1.1 or older.

### Implementation notes

Adds no requirement. The Go client default already meets R1, so no code needs to change. Leave the minimum version
unset, or set it to TLS 1.2 or higher.

### Justification

A floor of TLS 1.2 keeps TLS 1.1 and older out of the connections that carry the identity provider's keys (R1). Because
the Go default already meets it, R1 costs no code today. It makes a later change that lowers the minimum version fail a
rule, where it would otherwise be a free choice.

## Consequences

Positive:

- A change that lowers the minimum version of a client connection violates R1, so it no longer passes as the
  implementer's choice.

Negative:

- An identity provider that offers only TLS 1.1 or older cannot be reached (R1). This already holds with the Go default.
````

### Message to the user

I wrote `docs/adr/0007-use-tls-1-2-or-later-for-outgoing-connections.md` as `Proposed`. I assumed that the owner is `example-security-architect`, who is also the only approver. It has no open points. Once the architect approves it, it can be set to `Accepted` and given a date.

- **Why it is a rule.** The security architect chose this requirement, and the Go default only happens to meet it. I therefore wrote a rule instead of treating it as a guarantee of a dependency. The rule states the floor, not "sets no minimum version", so only a change that lowers the floor can violate it.
- **Layer tags.** I tagged R1 `verify` and `server`, because I could not tell which package opens outgoing connections. Correct the tags if the connections come from one place only. I scoped the rule to token-gate. `token-admin` is not covered.
- **Checks.** I left out **Confirmation**, because no check exists yet. I suggest a test that connects to a local TLS server capped at TLS 1.1 and expects the handshake to fail.
- **Trailers.** The Go default already meets R1, so no code has to change. Any later change that touches how connections are configured should end its commit message and pull request description with `Implements: ADR-0007 R1`.
- **Existing records.** No existing record decides the same case, so no exception is needed.
