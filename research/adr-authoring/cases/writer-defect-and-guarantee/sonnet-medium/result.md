## Request 1

### File: docs/adr/0007-support-token-gate-under-docker-without-kubernetes.md

````markdown
# Support token-gate under Docker without Kubernetes, with a Compose example that CI starts

## Status

Proposed

## Context

token-gate ships as a container image and as a Helm chart. The records of this repository do not say whether an operator
may run the image without Kubernetes. Operators who run Docker alone have no example of a working setup and no
assurance that one keeps working as token-gate changes.

## Decision

We will support token-gate under Docker without Kubernetes, configured by environment variables and mounted files
alone. The repository ships a Compose example, and a CI job starts it on every pull request.

### Terms

- **Compose example**: the Docker Compose file or files under `deploy/docker/` that start token-gate (R1).
- **ready**: the state in which `GET /ready` returns `<ready status>` (O1).

### Rules

#### Support under Docker

- **R1** (`docker`). The repository ships a Compose example under `deploy/docker/` that starts token-gate with its
  configuration given by environment variables and mounted files alone, and without a Kubernetes cluster.

#### Check in CI

- **R2** (`ci`). A CI job runs on every pull request, starts the Compose example with images built from the checkout of
  the pull request (O2), calls `GET /ready`, and fails the pull request check when token-gate is not ready.

### Confirmation

- **R1**: the CI job of R2 fails when the Compose example does not start token-gate.

### Justification

Operators without Kubernetes get a documented, supported way to run token-gate (R1). A Compose file that no job starts
can break unnoticed, so the job starts it on every pull request (R2).

### Alternatives considered

- **A1. Keep the Helm chart as the only supported deployment.** Operators without Kubernetes would assemble their own
  container setup and find breakage on their own. Rejected by R1.

## Consequences

Negative:

- Every pull request pays for a CI job that builds the images and starts the Compose example (R2). In return, a change
  that breaks the start under Docker fails before it merges.

## Open points

- **O1.** Which HTTP status of `GET /ready` means ready? The architect decides. It affects R2 and the term **ready**.
- **O2.** Assumption: the CI job builds the images from the checkout of the pull request, rather than pulling published
  images. The architect confirms or corrects it. It affects R2.
````

### Message to the user

I wrote ADR-0007 as `Proposed`. Two open points block acceptance: the HTTP status of `GET /ready` that counts as ready (O1), and whether the CI job builds the images from the pull request (O2, my assumption).

Your open question about the entrypoint is not a decision, so the record has no rule for it. The platform base image contract and the platform's guide for service images already say to keep its entrypoint and set the binary as `CMD`. `build/token-admin/Dockerfile` follows that contract. `build/token-gate/Dockerfile` departs from it with no recorded reason. Restoring the entrypoint is a fix, so I propose this issue:

- **Type:** Bug
- **Title:** token-gate image replaces the platform entrypoint, so certificates under `/tmp/cert` are ignored
- **Contract:** the README of `ghcr.io/example/platform-base` says `/usr/bin/entrypoint.sh` adds every `.crt`, `.cer`, or `.pem` file under `/tmp/cert` to the trust store, runs the scripts in `/app/init.d`, and then runs its arguments. The platform's guide for service images says to keep that entrypoint and set the service's binary as `CMD`.
- **Departure:** `build/token-gate/Dockerfile` ends with `ENTRYPOINT ["/usr/local/bin/token-gate"]`, and `build/token-admin/Dockerfile` ends with `CMD ["token-admin"]`.
- **Fix:** replace the `ENTRYPOINT` line with a `CMD` line for the token-gate binary. Also add `emptyDir` volumes at `/etc/ssl/certs` and `/usr/local/share/ca-certificates` to the chart, because the base entrypoint writes there and the Pod's root file system is read-only.

The record does not mention `/tmp/cert`, the issue, or the fix.

I did not add an Owner or Participants heading, because I can't see whether records 0001 to 0006 carry them. If they do, tell me who the owner is and I'll add the headings. I tagged R1 `docker` and R2 `ci` from the layer map in the guide.

## Request 2

### File: docs/adr/0007-refuse-tokens-with-alg-none-and-hmac-algorithms.md

````markdown
# Refuse tokens with the algorithm `none` or an HMAC algorithm, with HTTP 401 and a reason code

## Status

Proposed

## Context

token-gate checks the token of each request before policy evaluation. `internal/verify` verifies signatures with the
`jwx` library and passes it every key that the JWKS of an issuer holds.

`jwx` refuses a token whose `alg` is `none` when it verifies a signature. It accepts `HS256`, `HS384`, and `HS512` when
the key set holds a symmetric key. An issuer whose JWKS holds a symmetric key therefore has HMAC-signed tokens verified
today.

## Decision

We will refuse a token whose header names the algorithm `none` with HTTP 401 and the reason code `TOKEN_ALG_NONE`. We
will refuse a token signed with `HS256`, `HS384`, or `HS512` with HTTP 401 and the reason code `TOKEN_ALG_SYMMETRIC`.

### Terms

- **none token**: a token whose header member `alg` is the string `none`, compared case-sensitively.
- **symmetric token**: a token whose header member `alg` is exactly `HS256`, `HS384`, or `HS512`, compared
  case-sensitively.

### Rules

#### Refused algorithms

- **R1** (`verify`, `server`). token-gate refuses a request whose token is a none token with HTTP 401 and the reason
  code `TOKEN_ALG_NONE`.
- **R2** (`verify`, `server`). token-gate refuses a request whose token is a symmetric token with HTTP 401 and the
  reason code `TOKEN_ALG_SYMMETRIC`, whether or not the signature would verify and also where the JWKS of the issuer
  holds a symmetric key.

### Implementation notes

Adds no requirement. Read `alg` from the token header before the signature check, and map it to the two reason codes
there. That also covers a symmetric key that `jwx` would otherwise accept.

### Justification

`jwx` already refuses a none token at signature verification, but a refusal that names `TOKEN_ALG_NONE` lets a caller
tell this case from other failures (R1). `jwx` accepts HMAC when the key set holds a symmetric key, and `internal/verify`
passes it every key of the JWKS, so only an explicit refusal keeps HMAC-signed tokens out (R2).

### Alternatives considered

- **A1. Accept HMAC with a shared secret per issuer.** The security review considered this and rejected it. R2 forbids
  it. The notes of the review record no further reason.

## Consequences

Negative:

- A token that an issuer signs with `HS256`, `HS384`, or `HS512` gets HTTP 401 with `TOKEN_ALG_SYMMETRIC` (R2). This
  includes an issuer whose JWKS holds a symmetric key and whose tokens verify today. Such an issuer must move to an
  asymmetric algorithm.

## Open points

- **O1.** Assumption: the reason code travels in the existing way that token-gate reports the reason of a refusal. If it
  does not, the security architect names the field of the response that carries it. It affects R1 and R2.
````

### Message to the user

I wrote ADR-0007 as `Proposed`. O1 blocks acceptance: I assumed that reason codes already have a place in the 401 response. Tell me if they don't, and name the field.

- **Why R1 exists:** `jwx` already refuses `none`, so that part is a guarantee of the library and I stated it as a fact in Context. R1 covers the decision that remains: the 401 and the reason code `TOKEN_ALG_NONE`.
- **A1:** the notes say HMAC with a shared secret per issuer was rejected but give no reason. What was the reason? I'll add it to A1.
- **Layers:** I tagged both rules `verify` and `server`, because `internal/verify` decides the refusal and `internal/server` presumably writes the HTTP status. Correct me if the status comes from one package alone.
- **Precedence:** I can't see records 0001 to 0006, so I did not check them for rules on the same refusals. If one of them already decides the 401 for a failed token, tell me and I'll add the precedence wording.
- **Upgrade effect:** an issuer whose JWKS holds a symmetric key stops authenticating after this change. I listed that under Negative.

## Request 3

### File: docs/adr/0007-require-tls-1-2-or-later-for-outgoing-connections.md

````markdown
# Require TLS 1.2 or later on the outgoing TLS connections of token-gate

## Status

Proposed

## Context

token-gate opens TLS connections as a client. The `crypto/tls` client of Go refuses TLS 1.1 and older by default (the
documentation of `Config.MinVersion` in `crypto/tls`), and token-gate sets no minimum version of its own. The
requirement therefore holds today because of the default of the library, and a change to that default, or code that sets
a lower minimum, would end it without any decision.

## Decision

We will use TLS 1.2 or later on every outgoing TLS connection of token-gate.

### Terms

- **outgoing TLS connection**: a TLS connection that the token-gate process opens as the client.

### Rules

#### Protocol version

- **R1** (`verify`, `server`). An outgoing TLS connection uses TLS 1.2 or later, and the connection attempt fails when
  the peer offers only TLS 1.1 or older.

### Implementation notes

Adds no requirement. The default of the `crypto/tls` client meets R1, so code that opens a connection needs no setting
for it. A test can start a TLS server limited to TLS 1.1 with `httptest` and check that the client fails to connect to
it.

### Justification

The rule states the requirement so that it does not depend on the default of one library version (R1).

### Alternatives considered

- **A1. Lower the minimum version to TLS 1.0 or 1.1 so that token-gate reaches older servers.** R1 forbids it.

## Consequences

Negative:

- token-gate cannot connect to a server that offers only TLS 1.1 or older (R1). This matches the behavior of the
  default today, so an existing installation sees no change on upgrade.
````

### Message to the user

I wrote ADR-0007 as `Proposed` with no open points. It could be accepted once the security architect signs off.

- **Rule or no rule:** I made this a rule, although `crypto/tls` already provides the behavior. The security architect decided the requirement for this system, and the default of a library can change. The default is a fact in Context. I did not file a Defect, because the code meets the decision.
- **Layers:** I tagged R1 `verify` and `server`, as the Go packages that most likely open connections. If another package opens them, such as an HTTP client for fetching the JWKS, tell me which and I'll change the tag.
- **Confirmation:** I left it out because no check exists yet. The test in Implementation notes would be the check once someone writes it.
- **A1:** the notes give no reason beyond the decision, so A1 explains only that R1 forbids it.
