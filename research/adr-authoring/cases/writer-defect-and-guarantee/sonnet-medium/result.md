## Request 1

### File: docs/adr/0007-support-token-gate-under-docker-without-kubernetes.md

````markdown
# Support token-gate under Docker without Kubernetes

## Status

Proposed

### Owner

`<owner account>`

### Participants and approvers

- Architect, `example-architect`: approves R1 to R3.

## Context

token-gate ships as a container image and a Helm chart. Operators who run the image under Docker alone have no chart
and no Kubernetes configuration to rely on.

These operators need to trust a private CA for the HTTPS calls that token-gate makes to the identity provider. The
platform base image `ghcr.io/example/platform-base` documents how, in its README. Its entrypoint,
`/usr/bin/entrypoint.sh`, adds every certificate in a `.crt`, `.cer`, or `.pem` file under `/tmp/cert` to the trust store
of the container, runs the scripts in `/app/init.d`, and then runs its arguments. Operators mount a CA certificate under
`/tmp/cert` for every image of the platform.

## Decision

We will support token-gate under Docker without Kubernetes, configured by environment variables and mounted files alone.
We will ship a Compose example, and a CI job will start it on every pull request.

### Terms

- **Compose example**: the Docker Compose file under `deploy/docker/` that starts token-gate.

### Rules

#### Running under Docker

- **R1** (`server`, `image`). token-gate starts and serves requests in a container that Docker runs with no Kubernetes
  cluster, and it reads its configuration from environment variables and mounted files alone.
- **R2** (`docker`). `deploy/docker/` holds a Compose example.

#### Checking the Compose example

- **R3** (`ci`). A CI job starts the Compose example on every pull request, calls `GET /ready` on token-gate, and fails
  when the response status is not 2xx.

### Confirmation

- **R1**, **R2**: the CI job of R3 fails when the Compose example does not start or when `GET /ready` does not succeed.
- **R3**: the trigger of the job in `.github/workflows/` covers every pull request.

### Justification

Operators without a cluster can run token-gate only if its start needs nothing but environment variables and mounted
files (R1). They can copy a working setup only if the Compose example exists (R2). A job that starts the example on every
pull request keeps it working as the service changes (R3). Operators trust a private CA with the same `/tmp/cert` mount
that the base image documents for every platform image, so the Docker setup needs no CA setting of its own (R1).

### Alternatives considered

- **A1. Support token-gate only through the Helm chart.** Rejected by R1: operators who run Docker without Kubernetes
  would have no supported setup.
- **A2. Ship the Compose example with no CI job.** Rejected by R3: nothing would show when a change breaks the example.

## Consequences

Negative:

- Every pull request pays for one more CI job that starts a container (R3).
- The Compose example is a second supported setup that changes to the configuration must keep working (R1, R2).

## Open points

- **O1.** R3 fails the CI job on a response status that is not 2xx. The notes say only that the job calls `GET /ready`.
  Which status or body counts as ready? The architect, `example-architect`, decides. It affects R3.
````

### Message to the user

I wrote ADR-0007 as `Proposed`. It stays that way until O1 (the status that counts as ready in R3) is answered. I also need the account for the **Owner** field. I left a placeholder.

The open question in the notes, whether to keep the binary as the entrypoint, is not in the record. The platform contract already answers it, so the current Dockerfile is a defect and not a decision. The base image README and the platform guide for service images both say to keep the base entrypoint and to set the service binary as `CMD`. `build/token-admin/Dockerfile` already does this. I propose this issue:

- **Type:** Bug
- **Title:** token-gate image replaces the platform base entrypoint, so certificates under `/tmp/cert` are ignored
- **Contract:** the entrypoint `/usr/bin/entrypoint.sh` of `ghcr.io/example/platform-base` adds the certificates under `/tmp/cert` to the trust store, runs `/app/init.d`, and then runs its arguments. `build/token-gate/Dockerfile` ends with `ENTRYPOINT ["/usr/local/bin/token-gate"]`, which skips all of that.
- **Fix:** remove the `ENTRYPOINT` line and set the binary as `CMD`. In the chart, add `emptyDir` volumes at `/etc/ssl/certs` and `/usr/local/share/ca-certificates`, because the root file system of the Pod is read-only and the base entrypoint writes to both paths.

The `ENTRYPOINT` line has no comment, and no record or issue explains it. If it is deliberate, tell me and I will turn it into a rule with its reason.

I did not state the `/tmp/cert` mount as a rule. The base image guarantees it, and I cited its README as the source in Context.

A pull request for the Compose example and the CI job should end with `Implements: ADR-0007 R2, R3`. The record binds changes only once it is `Accepted`.

## Request 2

### File: docs/adr/0007-refuse-tokens-whose-algorithm-is-none-or-hmac.md

````markdown
# Refuse tokens whose algorithm is none or HMAC

## Status

Proposed

### Owner

`<owner account>`

### Participants and approvers

- Security architect, `example-security-architect`: approves R1 and R2.

## Context

token-gate checks the token of each request before policy evaluation. `internal/verify` verifies signatures with the
`jwx` library.

`jwx` refuses a token whose `alg` is `none` when it verifies a signature. It accepts `HS256`, `HS384`, and `HS512` when
the key set holds a symmetric key. `internal/verify` passes it every key that the JWKS of an issuer holds, so a token
signed with HMAC verifies whenever the JWKS of its issuer holds a symmetric key.

## Decision

We will refuse a token whose header names the algorithm `none` or an HMAC algorithm, with HTTP 401 and a reason code for
each.

### Terms

- **token**: the token that token-gate checks on a request before policy evaluation.
- **names the algorithm**: the `alg` member of the header of a token has exactly that value. O1 asks whether
  other spellings count.
- **HMAC algorithm**: `HS256`, `HS384`, or `HS512`.

### Rules

#### Refused algorithms

- **R1** (`verify`, `server`). token-gate refuses a token whose header names the algorithm `none` with HTTP 401 and the
  reason code `TOKEN_ALG_NONE`.
- **R2** (`verify`, `server`). token-gate refuses a token whose header names an HMAC algorithm with HTTP 401 and the
  reason code `TOKEN_ALG_SYMMETRIC`, also where the JWKS of the issuer of the token holds a symmetric key.

### Implementation notes

Adds no requirement. Reading the `alg` member of the header before the token goes to `jwx` lets `internal/verify` return
the reason code for each case, whatever `jwx` does with the same token.

### Justification

Each reason code names the cause, so a caller can tell an unsigned token from a token signed with a shared secret (R1,
R2). `internal/verify` hands `jwx` every key of the JWKS of an issuer, so only a refusal that does not depend on the key
set keeps a symmetric key in that JWKS from making HMAC tokens verify (R2).

### Alternatives considered

- **A1. Accept HMAC with a shared secret per issuer.** Rejected by R2: a party that holds the shared secret to verify a
  token can also sign one.

## Consequences

Negative:

- A token signed with `HS256`, `HS384`, or `HS512` that verified because the JWKS of its issuer held a symmetric key gets
  HTTP 401 with `TOKEN_ALG_SYMMETRIC` after this change (R2). A test with such a JWKS should show it.

## Open points

- **O1.** R1 and R2 match the `alg` value exactly. A header with `None`, `NONE`, or `hs256` is either refused with the
  reason code of its algorithm, or left to the general handling of an invalid token. The security architect,
  `example-security-architect`, decides. It affects R1 and R2.
````

### Message to the user

I wrote ADR-0007 as `Proposed`. It stays that way until O1 (whether `None` or `hs256` count) is answered. I also need the account for the **Owner** field. I left a placeholder.

- **Rejection reason:** your notes don't say why HMAC with a shared secret was rejected. The reason in A1 is mine, so please confirm or replace it.
- **Reason code:** I did not state where the response carries the reason code. Records 0001 to 0006 may already define that, and I could not search them. Please check them for rules about 401 responses and reason codes before this record is accepted.
- **Why R1 is a rule:** `jwx` already refuses `none`, but the 401 and `TOKEN_ALG_NONE` are a decision, so R1 is a rule. R2 covers a real gap, because `internal/verify` passes every key of the JWKS to `jwx`.
- **Layer tags:** I tagged both rules `verify` and `server`, assuming `internal/verify` finds the algorithm and `internal/server` builds the 401. Please correct the tags if that split is wrong.
- **Tests:** no check exists yet, so I left out **Confirmation**. Add tests for R1 and R2 when the code lands. Include a JWKS that holds a symmetric key.
- **Trailers:** the code change should end with `Implements: ADR-0007 R1, R2`. The record binds changes only once it is `Accepted`.

## Request 3

### File: docs/adr/0007-use-tls-1-2-or-later-for-outgoing-connections.md

````markdown
# Use TLS 1.2 or later for every outgoing TLS connection of token-gate

## Status

Proposed

### Owner

`<owner account>`

### Participants and approvers

- Security architect, `example-security-architect`: approves R1.

## Context

The `crypto/tls` client of Go refuses TLS 1.1 and older by default. token-gate sets no minimum TLS version of its own, so
its outgoing connections use TLS 1.2 or later because of that default.

## Decision

We will use TLS 1.2 or later for every outgoing TLS connection of token-gate.

### Terms

- **outgoing TLS connection**: a TLS connection that a token-gate process opens as the client, including one that a
  library called by token-gate opens.

### Rules

#### Protocol version

- **R1** (`verify`, `server`). An outgoing TLS connection of token-gate completes its handshake only with TLS 1.2 or a
  later version.

### Implementation notes

Adds no requirement. Leaving the minimum version at the Go default meets R1. Setting `MinVersion` to `tls.VersionTLS12`
on the shared client configuration also meets R1, and keeps it from depending on the default of a Go release.

### Justification

RFC 8996 deprecates TLS 1.0 and TLS 1.1, so a connection that falls back to either version gives up the protections of
later versions (R1).

### Alternatives considered

- **A1. Accept TLS 1.0 and TLS 1.1 for a peer that offers nothing newer.** Rejected by R1: RFC 8996 deprecates both
  versions.

## Consequences

Negative:

- token-gate cannot reach a peer that offers only TLS 1.1 or older (R1).
````

### Message to the user

I wrote ADR-0007 as `Proposed`. No open point blocks it, so once the team signs off, set the status to `Accepted` and add the **Date** heading. I also need the account for the **Owner** field. I left a placeholder.

- **Code change:** token-gate meets R1 today through the Go default, so the record needs no code change. A test is worth adding: a TLS server limited to TLS 1.1 that the client must fail to reach. I left out **Confirmation** because no check exists yet.
- **Layer tags and scope:** I tagged R1 with `verify` and `server`, assuming those two packages open the outgoing connections. Without a checkout I could not confirm that no `tls.Config` or custom transport in the repository sets `MinVersion` below TLS 1.2. Please check that, because R1 applies to all of them.
- **Alternative:** A1 is mine, since your notes name no rejected option. Remove it if you don't want it.
- **Trailers:** the code change should end with `Implements: ADR-0007 R1`. The record binds changes only once it is `Accepted`.
