## Request 1

### File: docs/adr/0007-support-token-gate-under-docker-without-kubernetes.md

````markdown
# Support token-gate under Docker without Kubernetes, configured by environment variables and mounted files

## Status

Proposed

### Owner

<owner>

### Participants and approvers

- Architect, `example-architect`: approves R1 to R3.

## Context

token-gate ships as a container image and as a Helm chart. Operators who run no Kubernetes cluster have no supported way
to run the image.

Operators who run the image under Docker need to trust a private CA for the HTTPS calls to the identity provider. The
README of the platform base image states that its entrypoint, `/usr/bin/entrypoint.sh`, adds every certificate in a
`.crt`, `.cer`, or `.pem` file under `/tmp/cert` to the trust store of the container, runs the scripts in
`/app/init.d`, and then runs its arguments. Operators mount the certificate of their CA under `/tmp/cert`, as for every
image of the platform.

## Decision

We will support token-gate under Docker without Kubernetes, configured by environment variables and mounted files alone.
The repository ships a Compose example, and a CI job starts it on every pull request.

### Rules

#### Support under Docker

- **R1** (`server`). token-gate starts and serves requests when its settings come from environment variables and mounted
  files alone, with no access to a Kubernetes API.
- **R2** (`docker`). `deploy/docker/` holds a Compose example that starts token-gate with its settings given by
  environment variables and mounted files alone.
- **R3** (`ci`). A CI job starts the Compose example under `deploy/docker/` on every pull request, calls `GET /ready` on
  the started token-gate, and fails when the call does not return a 2xx status.

### Confirmation

- **R1**: the CI job of R3 starts token-gate under Docker with no Kubernetes API, and fails when it does not become
  ready.
- **R2**: the CI job of R3 starts the Compose example and fails when the example does not start.
- **R3**: the CI job itself.

### Justification

Operators without a cluster can run token-gate only where the service needs nothing from Kubernetes (R1) and where the
repository shows a working setup (R2). A job that starts the example on every pull request keeps that setup working
(R3).

## Consequences

Negative:

- Every pull request pays for the start of the Compose example in CI (R3).
- The Docker setup is a second supported way to run token-gate, so a change to settings has to keep both it and the
  chart working (R1, R2).

## Open points

- **O1.** R3 assumes that a ready token-gate answers `GET /ready` with a 2xx status. Does it answer with a specific
  status, such as 200? `example-architect` decides; the answer affects R3.
````

### Message to the user

I wrote ADR-0007 with status `Proposed`. It has rules R1 to R3 for the Docker support, the Compose example, and the CI job. Three things need your input:

- **Owner.** The Owner field holds the placeholder `<owner>`. Which GitHub account owns this record?
- **O1 blocks acceptance.** I assumed that `GET /ready` returns a 2xx status when token-gate is ready. Please confirm that, or give the exact status.
- **The entrypoint question is not in the record.** Keeping the binary as the entrypoint departs from a contract, so it is a defect and not a decision. The README of `ghcr.io/example/platform-base` and the platform guide for service images say to keep the base entrypoint and set the binary as `CMD`. `build/token-admin/Dockerfile` already does this with `CMD ["token-admin"]`. `build/token-gate/Dockerfile` ends with `ENTRYPOINT ["/usr/local/bin/token-gate"]`, and no record or issue explains that line. The `/tmp/cert` behavior is a guarantee of the base image, so it gets no rule. The record only states it as a fact in Context.

Proposed issue (I found no existing issue that reports this):

- **Type:** Bug
- **Title:** The token-gate image replaces the entrypoint of `platform-base`, so certificates under `/tmp/cert` are ignored
- **Contract:** the README of `ghcr.io/example/platform-base` and the platform guide for service images say to keep `/usr/bin/entrypoint.sh` and set the service binary as `CMD`.
- **Fix:** remove the `ENTRYPOINT` line from `build/token-gate/Dockerfile` and end it with `CMD ["token-gate"]`, as `token-admin` does. The chart then needs `emptyDir` volumes at `/etc/ssl/certs` and `/usr/local/share/ca-certificates`, because the base entrypoint writes there and the Pod has a read-only root file system. These volumes belong in the same issue.

Until that issue is fixed, a CA certificate mounted under `/tmp/cert` has no effect in the token-gate image.

## Request 2

### File: docs/adr/0007-refuse-tokens-with-algorithm-none-or-hmac.md

````markdown
# Refuse a token whose algorithm is `none` or an HMAC algorithm

## Status

Proposed

### Owner

<owner>

### Participants and approvers

- Security architect, `example-security-architect`: approves R1 and R2.

## Context

token-gate checks the token of each request before policy evaluation. `internal/verify` verifies signatures with the
`jwx` library. `jwx` refuses a token whose `alg` is `none` when it verifies a signature. `jwx` accepts `HS256`, `HS384`,
and `HS512` when the key set holds a symmetric key, and `internal/verify` passes it every key that the JWKS of an issuer
holds. A symmetric key in the JWKS of an issuer therefore makes a token signed with an HMAC algorithm verify.

## Decision

We will refuse a token whose header names the algorithm `none` or an HMAC algorithm, with HTTP 401 and a reason code
that names the algorithm class.

### Terms

- **header algorithm**: the value of the `alg` member in the header of a token.
- **reason code**: the code that token-gate reports with a refusal of a token, in the place where it reports the reason
  codes of its other refusals of a token (O1).

### Rules

#### Refused algorithms

- **R1** (`verify`, `server`). A token whose header algorithm is `none` is refused with HTTP 401 and the reason code
  `TOKEN_ALG_NONE`.
- **R2** (`verify`, `server`). A token whose header algorithm is `HS256`, `HS384`, or `HS512` is refused with HTTP 401
  and the reason code `TOKEN_ALG_SYMMETRIC`, also where the JWKS of its issuer holds a symmetric key for which the
  signature of the token verifies.

### Implementation notes

Adds no requirement. `jwx` already refuses `none` at signature verification, so the code only has to report that refusal
with the status and the reason code of R1. For R2, check the header algorithm before signature verification, or pass
`jwx` only the asymmetric keys of the JWKS. Add a test with a JWKS that holds a symmetric key and a token signed with
`HS256`.

### Justification

`jwx` accepts an HMAC algorithm for a symmetric key, and `internal/verify` hands it every key of the JWKS, so R2 is
needed to close that path. R1 fixes the status and the reason code of a refusal that `jwx` already makes, so the answer
does not depend on an error of the library.

### Alternatives considered

- **A1. Accept HMAC with a shared secret per issuer.** Rejected by R2: the security review considered it and rejected
  it. The verifier would hold the same secret that signs the tokens of the issuer.

## Consequences

Negative:

- A client whose issuer signs tokens with an HMAC algorithm gets HTTP 401 with `TOKEN_ALG_SYMMETRIC`, also where its
  tokens verify today because the JWKS of the issuer holds a symmetric key (R2).

Follow-ups:

- Tell the operators of issuers that sign with an HMAC algorithm to move to an asymmetric algorithm before this record
  takes effect.

## Open points

- **O1.** The notes do not say where the reason code is reported. This record assumes the place that token-gate already
  uses for the reason codes of its other refusals of a token. Is that right, or does the reason code go elsewhere, such
  as a response header? `example-security-architect` decides; the answer affects R1 and R2.
- **O2.** Does a header algorithm that differs from `none`, `HS256`, `HS384`, or `HS512` only in letter case, such as
  `None` or `hs256`, get the same status and reason code, or another refusal? `example-security-architect` decides; the
  answer affects R1 and R2.
````

### Message to the user

I wrote ADR-0007 with status `Proposed`. Two open points block acceptance:

- **O1:** where the reason code is reported. I assumed the place token-gate already uses for its other token refusals.
- **O2:** whether letter-case variants such as `None` or `hs256` get the same status and code.

The Owner field holds the placeholder `<owner>`. Which GitHub account owns this record?

- **R2 is not met by the code today.** `internal/verify` passes `jwx` every key of the JWKS, so an HS256 token verifies when the JWKS holds a symmetric key. The change that implements R2 has to stop that. Existing clients of such issuers will get 401, and Consequences names this.
- **R1.** `jwx` already refuses `none`. R1 is still a rule, because the 401 status and the reason code are decisions of this system.
- **A1.** The notes give no reason for rejecting a shared secret per issuer. The reason in A1 is only the fact that the verifier would hold the signing secret. Please replace it with the review's own reason if it differs.
- **Precedence.** I could not read records 0001 to 0006, so I did not check them for rules that decide the same case, such as other 401 reasons.

## Request 3

### File: docs/adr/0007-use-tls-1-2-or-later-for-outgoing-connections.md

````markdown
# Use TLS 1.2 or later for every outgoing TLS connection of token-gate

## Status

Proposed

### Owner

<owner>

### Participants and approvers

- Security architect, `example-security-architect`: approves R1.

## Context

The `crypto/tls` client of Go refuses TLS 1.1 and older by default. token-gate sets no minimum TLS version of its own, so
its minimum is the default of the Go toolchain that builds it.

## Decision

We will require TLS 1.2 or later for every outgoing TLS connection of token-gate.

### Terms

- **outgoing TLS connection**: a TLS connection that a process of token-gate opens as the client, to any host.

### Rules

#### Minimum TLS version

- **R1** (`verify`, `server`). An outgoing TLS connection negotiates TLS 1.2 or later, and its handshake fails where the
  server offers only TLS 1.1 or an older version.

### Implementation notes

Adds no requirement. The default of the Go client already meets R1, so no code change is needed. To keep R1 independent
of the toolchain default, set `MinVersion: tls.VersionTLS12` in every `tls.Config` that token-gate builds for a client.
A test can start a local TLS server limited to TLS 1.1 and check that the client fails the handshake.

### Justification

R1 makes the minimum version a decision of this system. Without it, the minimum depends on a default that a toolchain
change or a new `tls.Config` could alter.

## Consequences

Negative:

- token-gate cannot reach a server that offers only TLS 1.1 or an older version (R1).
````

### Message to the user

I wrote ADR-0007 with status `Proposed`. It has no open points, so it can be accepted once the security architect signs off.

The Owner field holds the placeholder `<owner>`. Which GitHub account owns this record?

- **Why it has a rule.** The Go default already meets the requirement, but the security architect chose it, so it is a decision. I wrote R1 as the outcome (TLS 1.2 or later) and not as the mechanism, so it holds whether or not the code sets `MinVersion`.
- **Scope.** The rule covers outgoing connections only. The notes say nothing about TLS for connections that token-gate accepts.
- **Code change.** None is needed. Setting `MinVersion` explicitly is a recommendation in Implementation notes, not a requirement.
- **Precedence.** I could not read records 0001 to 0006, so I did not check them for rules on the same case.
