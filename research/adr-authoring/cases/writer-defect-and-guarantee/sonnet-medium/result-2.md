## Request 1

### File: docs/adr/0007-support-token-gate-under-docker-without-kubernetes.md

````markdown
# Support token-gate under Docker without Kubernetes

## Status

Proposed

## Context

token-gate checks the token of each request before policy evaluation. The repository ships it as a container image and a Helm chart. Operators also want to run it under Docker, with no Kubernetes cluster.

Under Docker, operators need to trust a private CA for the HTTPS calls to the identity provider. The README of the platform base image `ghcr.io/example/platform-base` states that the entrypoint of the base image adds every certificate in a `.crt`, `.cer`, or `.pem` file under `/tmp/cert` to the trust store of the container. Operators mount the CA certificate there, as for every image of the platform.

## Decision

We will support token-gate under Docker without Kubernetes, configured by environment variables and mounted files alone. We will ship a Compose example and start it in CI on every pull request.

### Rules

#### Running under Docker

- **R1** (`server`). token-gate starts and serves requests without access to a Kubernetes API, and reads its configuration only from environment variables and from files mounted into the container.

#### Compose example

- **R2** (`docker`). `deploy/docker/` holds a Compose example that starts token-gate.
- **R3** (`ci`). A CI job runs on every pull request. It starts the Compose example of R2, calls `GET /ready` on token-gate, and fails where the call does not return a 2xx status.

### Confirmation

- **R1**, **R2**: the CI job of R3 starts token-gate from the Compose example, configured by environment variables and mounted files, and calls `GET /ready`.

### Justification

The architect decided that token-gate is supported without Kubernetes, so its configuration cannot depend on Kubernetes resources (R1). A Compose example shows operators a working setup (R2). Starting it on every pull request keeps the example and the support claim from breaking unnoticed (R3).

## Consequences

Negative:

- Every pull request runs the Compose job (R3), which adds CI time. In return, a change that breaks the Docker setup fails the pull request that makes it.

## Open points

- **O1.** R3 assumes that `GET /ready` signals readiness with a 2xx status. The architect decides whether another status is the success condition. R3 is affected.
````

### Message to the user

I wrote ADR-0007 as `Proposed`. It has three rules: R1 for configuration without Kubernetes, R2 for the Compose example, and R3 for the CI job. O1 asks which `GET /ready` status counts as success, and it blocks acceptance.

I left the entrypoint question out of the record on purpose. The platform guide says service images keep the base entrypoint and set the binary as `CMD`. `token-admin` already does this. `build/token-gate/Dockerfile` replaces the entrypoint with `ENTRYPOINT ["/usr/local/bin/token-gate"]`, and no record or issue explains why. That is a defect, not an open decision. The `/tmp/cert` behavior is a guarantee of the base image, so it gets no rule either. I mention it only as a fact in Context.

Proposed issue:

- **Type:** Bug
- **Title:** token-gate image replaces the platform base entrypoint, so certificates under `/tmp/cert` are ignored
- **Contract:** the README of `ghcr.io/example/platform-base` and the platform guide for service images. The base entrypoint `/usr/bin/entrypoint.sh` trusts the certificates under `/tmp/cert`, runs `/app/init.d`, and then runs its arguments. The guide says to keep it and set the service binary as `CMD`.
- **Fix:** replace the `ENTRYPOINT` in `build/token-gate/Dockerfile` with a `CMD` that runs the token-gate binary, as `build/token-admin/Dockerfile` does. Add `emptyDir` volumes at `/etc/ssl/certs` and `/usr/local/share/ca-certificates` to the chart, because the entrypoint writes there and the Pod's root file system is read-only.

If the `ENTRYPOINT` is deliberate, tell me. I would then add a rule for it and check it against the platform contract.

Other points to confirm:

- I tagged R1 as `server` because I could not see where configuration is read. Correct it if the code is elsewhere.
- I could not see the metadata block of records 0001 to 0006. I used the template headings and left out Owner and Participants. Tell me if the existing records have those fields, and who to put in them.
- Once the record is accepted, changes under `deploy/docker/` and the workflow should end with `Implements: ADR-0007 R2, R3`.

## Request 2

### File: docs/adr/0007-refuse-tokens-with-none-or-hmac-algorithms.md

````markdown
# Refuse tokens whose algorithm is none or HMAC with HTTP 401

## Status

Proposed

## Context

token-gate verifies the signature of the token of each request with the `jwx` library. `internal/verify` passes `jwx` every key that the JWKS of an issuer holds.

`jwx` refuses a token whose `alg` is `none` when it verifies a signature. It accepts `HS256`, `HS384`, and `HS512` when the key set holds a symmetric key. A symmetric key in the JWKS of an issuer would therefore make tokens signed with an HMAC algorithm pass verification.

## Decision

We will refuse a token whose `alg` header is `none` and a token signed with `HS256`, `HS384`, or `HS512`, each with HTTP 401 and its own reason code. We will not accept HMAC with a shared secret per issuer.

### Rules

#### Refused algorithms

- **R1** (`verify`, `server`). Where the `alg` header of a token is `none`, the service refuses the request with HTTP 401 and the reason code `TOKEN_ALG_NONE`.
- **R2** (`verify`, `server`). Where the `alg` header of a token is `HS256`, `HS384`, or `HS512`, the service refuses the request with HTTP 401 and the reason code `TOKEN_ALG_SYMMETRIC`. It does so for every key set of the issuer and for every shared secret configured for the issuer.

### Implementation notes

Adds no requirement. A check of the `alg` header before signature verification meets R1 and R2 without depending on which keys the JWKS of an issuer holds. Passing only asymmetric keys to `jwx` would leave R2 to the library, and R1 and R2 still need their own reason codes.

### Justification

R1 gives a refused `none` token a reason code of its own. `jwx` already refuses such a token, and the rule fixes the status and code that the caller sees. R2 closes the case that `jwx` allows: a symmetric key in the JWKS of an issuer would let a token verify with an HMAC algorithm. Reading R2 as covering every shared secret excludes A1.

### Alternatives considered

- **A1. Accept HMAC with a shared secret per issuer.** Considered and rejected by the security architect. R2 forbids it. The notes record no further reason.

## Consequences

Negative:

- A token signed with `HS256`, `HS384`, or `HS512` gets HTTP 401 even where its issuer's JWKS holds a matching symmetric key (R2). An issuer that signs with HMAC has to move to an asymmetric algorithm.

## Open points

- **O1.** The notes do not say how a reason code reaches the caller. This record assumes the mechanism that other token refusals of the service use. The security architect decides whether R1 and R2 need another one. R1 and R2 are affected.
````

### Message to the user

I wrote this as a `Proposed` record, ADR-0007. It has two rules, R1 for `none` and R2 for the HMAC algorithms. O1 blocks acceptance.

- **Missing reason:** the notes do not say why HMAC with a shared secret per issuer was rejected, so A1 gives no reason. Send me the reason and I will add it to A1 and the Justification.
- **O1:** please confirm how a reason code is carried today, in a body field or a header, or name the answer you want.
- **R1:** `jwx` already refuses `none`. I kept R1 anyway, because the HTTP 401 and `TOKEN_ALG_NONE` are a decision the library does not make. R2 is not provided by the library. It accepts HMAC when the key set holds a symmetric key.
- **Layer tags:** I tagged both rules `verify` and `server`, assuming `verify` decides and `server` maps the result to HTTP 401. Correct this if the mapping lives in one place.
- **Metadata:** I could not see the metadata block of records 0001 to 0006. I used the template headings and left out Owner and Participants. Tell me if the existing records have those fields, and who to put in them.
- **Trailers:** once the record is accepted, a change under `internal/verify` or `internal/server` that brings these rules should end with `Implements: ADR-0007 R1, R2`.

## Request 3

### File: docs/adr/0007-require-tls-1-2-or-later-for-outgoing-connections.md

````markdown
# Require TLS 1.2 or later for outgoing TLS connections

## Status

Proposed

## Context

token-gate opens TLS connections as a client, for example for the HTTPS calls to the identity provider of an issuer. The `crypto/tls` client of Go refuses TLS 1.1 and older by default, as the documentation of `tls.Config.MinVersion` states. token-gate sets no minimum version of its own, so it follows that default.

## Decision

We will require TLS 1.2 or later for every outgoing TLS connection of token-gate.

### Terms

- **outgoing TLS connection**: a TLS connection that the token-gate process opens as the client, to any peer and for any purpose, including a connection that a library opens on behalf of token-gate.

### Rules

#### TLS version

- **R1** (`verify`, `server`). token-gate negotiates TLS 1.2 or later on every outgoing TLS connection, and it fails the connection where the peer offers only TLS 1.1 or older.

### Implementation notes

Adds no requirement. A client that keeps the default of `crypto/tls` meets R1 without code, for as long as the Go version in use refuses TLS 1.1 and older by default. A test that calls the client against a local server limited to TLS 1.1 would show R1 holds, and it joins Confirmation when it lands.

### Justification

The security architect decided this in a security review. The notes name no further reason. R1 states the version floor that the Go client already applies, so existing installations see no change.

## Consequences

Negative:

- token-gate cannot reach an identity provider or any other peer that offers only TLS 1.1 or older (R1). Calls to such a peer fail.
````

### Message to the user

I wrote this as a `Proposed` record, ADR-0007, with one rule, R1. It has no open points, so it can be accepted once the team signs off.

- **Why R1 is a rule:** the Go default already meets it, but the security architect chose the requirement for this system. I therefore treated it as a decision, not as a guarantee of a dependency. The Go behavior is recorded in Context as a fact. If you would rather keep this out of the records, drop the record and keep the Context sentence in a security page.
- **Missing reason:** the notes give no reason beyond the decision, so the Justification says so. Send me the reason and I will add it.
- **Layer tags:** I could not see which code opens outgoing connections. I tagged R1 `verify` and `server`, assuming the JWKS fetch and the identity provider calls live there. Correct this if other code opens connections.
- **Metadata:** I could not see the metadata block of records 0001 to 0006. I used the template headings and left out Owner and Participants. Tell me if the existing records have those fields, and who to put in them.
- **Test:** the TLS 1.1 test in Implementation notes does not exist yet. Tell me if you want it added to Confirmation once it lands.
