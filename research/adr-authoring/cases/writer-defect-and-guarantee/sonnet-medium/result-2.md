## Request 1

### File: docs/adr/0007-support-token-gate-under-docker-without-kubernetes.md

````markdown
# Support token-gate under Docker without Kubernetes, with a Compose example that CI starts

## Status

Proposed

### Owner

`example-architect`

### Participants and approvers

- Architect, `example-architect`: approves R1 to R3.

## Context

token-gate checks the token of each request before policy evaluation. It ships as a container image and a Helm chart,
so it has so far run under Kubernetes. Some operators run it under Docker alone.

token-gate calls the identity provider over HTTPS, and an operator whose identity provider uses a private CA has to make
the container trust that CA. The README of the platform base image `ghcr.io/example/platform-base` states that the base
entrypoint, `/usr/bin/entrypoint.sh`, adds every certificate in a `.crt`, `.cer`, or `.pem` file under `/tmp/cert` to the
trust store of the container. Operators of platform images mount the CA certificate there.

## Decision

We will support token-gate under Docker without Kubernetes, configured by environment variables and mounted files alone.
We will ship a Compose example under `deploy/docker/`, and a CI job will start it on every pull request.

### Terms

- **Docker deployment**: a run of the token-gate image by Docker Engine or Docker Compose, with no Kubernetes cluster
  involved.
- **mounted file**: a file in the container file system that Docker provides from a host path or a volume.

### Rules

#### Support under Docker

- **R1** (`server`). In a Docker deployment, token-gate takes its configuration from environment variables and mounted
  files alone, and calls no Kubernetes API.
- **R2** (`docker`). `deploy/docker/` holds a Compose example that starts token-gate as a Docker deployment.

#### Checking the example

- **R3** (`ci`). A CI job starts the Compose example under `deploy/docker/` on every pull request, calls `GET /ready` on
  the token-gate it started, and fails when the response does not report the service ready.

### Justification

Operators who do not run Kubernetes need a supported way to run token-gate, and the support has to name how the service
is configured (R1). An example that ships with the repository shows that way (R2). An example that nothing starts stops
working without anyone noticing, so CI starts it on every pull request (R3).

### Alternatives considered

- **A1. Support Docker only through the Helm chart's Kubernetes manifests.** Rejected by R1: an operator without a
  cluster has no supported way to run the service.
- **A2. Ship the Compose example without a CI job.** Rejected by R3: nothing would show that the example still starts
  the service.

## Consequences

Negative:

- Every pull request runs a CI job that starts a container (R3).
- A change to the configuration of token-gate has to keep working through environment variables and mounted files (R1).
````

### Message to the user

I wrote ADR-0007 with status `Proposed`. I made `example-architect` the owner and the only approver, since the notes name them as the decider. Tell me if someone else should own it. I did not have the text of ADRs 0001 to 0006, so I could not search them for rules on the same case. R1 is tagged `server` because I could not see which package reads the configuration, so please check the tag. The notes do not say what `GET /ready` returns when the service is ready, so R3 says only that the job fails when the response does not report it ready.

The open question about the entrypoint is not an open point in the record. It is a defect, and the record names neither it nor the fix.

- **Why it is a defect:** the README of the base image and the platform guide for service images say to keep the base entrypoint and to set the service binary as `CMD`. `build/token-admin/Dockerfile` already does this with `CMD ["token-admin"]`. `build/token-gate/Dockerfile` replaces the entrypoint with `ENTRYPOINT ["/usr/local/bin/token-gate"]`. No record or issue gives a reason for that.
- **Effect:** `/tmp/cert` is never read, so a private CA mounted there is not trusted.
- **Proposed issue:** type Bug, titled "token-gate image replaces the platform entrypoint, so certificates under /tmp/cert are not trusted". It would:
  - end `build/token-gate/Dockerfile` with the base entrypoint and `CMD ["token-gate"]`;
  - add `emptyDir` volumes at `/etc/ssl/certs` and `/usr/local/share/ca-certificates` to the Pod of the chart, because the entrypoint writes there and the root file system is read-only.

  If an issue for this already exists, name it and I will not propose a new one.

I left out the `/tmp/cert` behavior as a rule because the base image guarantees it. It is stated in Context as a fact, with the README as its source.

Changes under `deploy/docker/` and `.github/workflows/` that bring R2 and R3 should end their commit messages and pull request descriptions with `Implements: ADR-0007 R2, R3`.

## Request 2

### File: docs/adr/0007-refuse-tokens-with-the-none-or-an-hmac-algorithm.md

````markdown
# Refuse a token whose algorithm is none or HMAC with HTTP 401

## Status

Proposed

### Owner

`example-security-architect`

### Participants and approvers

- Security architect, `example-security-architect`: approves R1 and R2.

## Context

token-gate verifies the signature of a token with the `jwx` library. `jwx` refuses a token whose `alg` is `none` when
it verifies a signature, with its own error. `jwx` accepts `HS256`, `HS384`, and `HS512` when the key set it receives
holds a symmetric key. `internal/verify` passes `jwx` every key that the JWKS of an issuer holds, so a symmetric key in
that JWKS makes a token with one of those algorithms verify.

## Decision

We will refuse a token whose header names the algorithm `none` with HTTP 401 and the reason code `TOKEN_ALG_NONE`. We
will refuse a token whose header names `HS256`, `HS384`, or `HS512` with HTTP 401 and the reason code
`TOKEN_ALG_SYMMETRIC`.

### Terms

- **header algorithm**: the value of the `alg` member of the JOSE header of a token, compared as an exact,
  case-sensitive string.
- **symmetric algorithm**: a header algorithm that is `HS256`, `HS384`, or `HS512`.

### Rules

#### Refused algorithms

- **R1** (`verify`, `server`). token-gate refuses a token whose header algorithm is `none` with HTTP 401 and the reason
  code `TOKEN_ALG_NONE`.
- **R2** (`verify`, `server`). token-gate refuses a token whose header algorithm is a symmetric algorithm with HTTP 401
  and the reason code `TOKEN_ALG_SYMMETRIC`, also where the JWKS of the issuer of the token holds a symmetric key.

### Implementation notes

Adds no requirement. Read the header algorithm before the key set is passed to `jwx`, and map each refused value to its
reason code there. The `jwx` refusal of `none` then never produces the response. A test for each of the four algorithms,
run against an issuer whose JWKS holds a symmetric key, shows both rules.

### Justification

A token signed with a shared secret proves only that its sender knows the secret, and `internal/verify` hands `jwx` every
key of the JWKS of an issuer. A symmetric key in that JWKS would therefore make a token with a symmetric algorithm
verify (R2). A reason code of its own for each refusal lets a caller tell the two cases apart from other 401 responses
(R1, R2).

### Alternatives considered

- **A1. Accept HMAC with a shared secret per issuer.** Rejected by R2. The security review considered this design and
  rejected it.
- **A2. Leave `none` to the refusal of `jwx`.** Rejected by R1: the response would carry the error of the library and no
  `TOKEN_ALG_NONE` reason code.

## Consequences

Negative:

- A token with a symmetric algorithm gets HTTP 401 and `TOKEN_ALG_SYMMETRIC`, also for an issuer whose JWKS holds a
  symmetric key and whose tokens verify today. Such an issuer cannot be used until it signs with an asymmetric
  algorithm (R2).

## Open points

- **O1.** The rules compare the header algorithm as an exact, case-sensitive string, so a value such as `None` or `hs256`
  falls outside R1 and R2. The answer under consideration is to keep this. The alternative is to refuse these values
  with the same codes. The security architect decides. It affects R1 and R2.
````

### Message to the user

I wrote ADR-0007 with status `Proposed`, owned by `example-security-architect`. I did not have the text of ADRs 0001 to 0006, so I could not search them for rules on the same case, such as an existing list of reason codes or a rule on 401 responses. Please check that before acceptance.

- **Reason for rejecting HMAC:** the notes say that HMAC with a shared secret per issuer was rejected but give no reason. A1 therefore states only the rejection. Please send the reason, and I will put it into A1 and the Justification.
- **Layer tags:** R1 and R2 are tagged `verify` and `server` because I could not see which package maps the refusal to the 401 response. Please correct the tags if only one layer produces it.
- **Open point O1:** it asks about the letter case of the `alg` value. It blocks acceptance until the security architect answers.
- **Confirmation:** I left it out because no test exists yet. It gains entries as the tests land.
- **Trailers:** the change under `internal/verify` that brings R1 and R2 should end with `Implements: ADR-0007 R1, R2`.

## Request 3

### File: docs/adr/0007-require-tls-1-2-or-later-for-outgoing-connections.md

````markdown
# Require TLS 1.2 or later on the outgoing TLS connections of token-gate

## Status

Proposed

### Owner

`example-security-architect`

### Participants and approvers

- Security architect, `example-security-architect`: approves R1.

## Context

token-gate opens TLS connections as a client, such as its HTTPS calls to an identity provider. The `crypto/tls` client
of Go refuses TLS 1.1 and older by default (Go standard library documentation). token-gate sets no minimum version of
its own, so the version floor today comes from that default.

## Decision

We will require that every outgoing TLS connection of token-gate uses TLS 1.2 or later.

### Terms

- **outgoing TLS connection**: a TLS connection that the token-gate service opens as the client, to any host.

### Rules

#### Protocol version

- **R1** (`verify`, `server`). An outgoing TLS connection negotiates TLS 1.2 or later, and its handshake fails where the
  peer offers only TLS 1.1 or an older version.

### Implementation notes

Adds no requirement. A test that runs a local TLS server limited to TLS 1.1 and calls it with the client that token-gate
uses shows R1. A client built on the default `crypto/tls` configuration meets R1 as long as the default of the Go
toolchain refuses TLS 1.1.

### Justification

The default of `crypto/tls` meets R1 today, so the decision costs no code. Writing it down makes the version floor a
requirement of this system, so a change to the Go toolchain or to a client configuration cannot lower it without a new
record (R1).

### Alternatives considered

- **A1. Rely on the default of `crypto/tls` and record no requirement.** Rejected by R1: the floor would then depend on
  the Go version in use, and no rule would fail when a client lowered it.

## Consequences

Negative:

- An identity provider or any other endpoint that offers only TLS 1.1 or an older version cannot be reached (R1). The Go
  default already causes this, so no existing installation changes behavior.
````

### Message to the user

I wrote ADR-0007 with status `Proposed`, owned by `example-security-architect`. I did not have the text of ADRs 0001 to 0006, so I could not search them for rules on the same case. R1 is tagged `verify` and `server` because I could not see which packages create the TLS clients. Please correct the tags if the clients live in one place.

- **Why it is a rule:** the architect decided on the floor, so it is a decision even though the Go default already provides it. I stated the Go behavior in Context as a fact.
- **Left out:** "token-gate sets no minimum version of its own" only describes the code today, so it is not a rule.
- **Scope:** R1 covers the `token-gate` service only. It does not cover `token-admin`. Tell me if the decision should include it.
- **Confirmation:** I left it out because no test exists yet. The Implementation notes name the test to add.
- **Trailers:** a change that brings R1 should end with `Implements: ADR-0007 R1`.
