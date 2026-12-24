## Request 1

### File: docs/adr/0007-support-token-gate-under-docker-without-kubernetes.md

````markdown
# Support token-gate under Docker without Kubernetes

## Status

Proposed

## Context

token-gate ships as a container image and a Helm chart. Operators also need to run it under Docker without Kubernetes,
where no chart supplies its configuration or files.

## Decision

We will support token-gate under Docker without Kubernetes, configured by environment variables and mounted files alone,
and keep that support working with a Compose example that CI starts.

### Rules

#### Running under Docker

- **R1** (`server`, `image`). token-gate runs under Docker without Kubernetes, and every setting it needs there can be
  supplied by environment variables and mounted files alone.
- **R2** (`docker`). `deploy/docker/` holds a Compose example that runs token-gate without Kubernetes, configured by
  environment variables and mounted files alone.

#### Continuous integration

- **R3** (`ci`). A CI job runs on every pull request, starts the Compose example under `deploy/docker/`, calls
  `GET /ready` on token-gate, and fails unless token-gate reports that it is ready.

## Consequences

Negative:

- A feature that needs a Kubernetes resource for its configuration also needs a way to be configured by environment
  variables or mounted files (R1).
- Every pull request pays the CI time of starting the Compose example (R3), which shows that the Docker setup still
  starts.
````

### Message to the user

I wrote ADR-0007 as `Proposed`. Set it to `Accepted` once the team signs off.

**The notes' open question is already settled.** The base image README and the platform's guide for service images say to keep `/usr/bin/entrypoint.sh` and set the service's binary as `CMD`. `build/token-admin/Dockerfile` does that. `build/token-gate/Dockerfile` departs from it, and nothing records why, so I treated it as a defect. The record therefore has no rule for `/tmp/cert`, the entrypoint, or the `emptyDir` volumes. Until the defect is fixed, mounting a private CA under `/tmp/cert` has no effect on token-gate.

Proposed issue:

> **Type:** Bug
>
> **Title:** token-gate image replaces the platform entrypoint, so certificates in `/tmp/cert` are not trusted
>
> `build/token-gate/Dockerfile` ends with `ENTRYPOINT ["/usr/local/bin/token-gate"]`, which replaces `/usr/bin/entrypoint.sh` of `ghcr.io/example/platform-base`. As a result, certificates under `/tmp/cert` are not added to the trust store, and the scripts in `/app/init.d` do not run.
>
> Contract: the base image README, and the platform's guide for service images (keep the entrypoint, set the binary as `CMD`).
>
> Fix: replace the `ENTRYPOINT` line with `CMD`. The chart runs the Pod with a read-only root file system, so also add `emptyDir` volumes at `/etc/ssl/certs` and `/usr/local/share/ca-certificates`. An `emptyDir` starts empty, so verify that public CAs are still trusted with the volumes mounted.

If the `ENTRYPOINT` line is deliberate, tell me why, because that changes this assessment.

- **Why support Docker?** The notes give no reason beyond the decision itself. If you have one, I can add it as the justification.
- **Existing records:** I did not have the text of ADR-0001 to ADR-0006, so check them for rules that overlap or conflict with ADR-0007 R1, ADR-0007 R2, or ADR-0007 R3.

## Request 2

### File: docs/adr/0007-refuse-unsigned-and-hmac-signed-tokens.md

````markdown
# Refuse unsigned tokens and tokens signed with HMAC

## Status

Proposed

## Context

token-gate checks the token of each request before policy evaluation, and `internal/verify` verifies signatures with the
`jwx` library. When `jwx` verifies a signature, it refuses a token whose `alg` is `none`. It accepts `HS256`, `HS384`,
and `HS512` when the key set holds a symmetric key, and `internal/verify` passes it every key in the JWKS of an issuer.

## Decision

We will refuse tokens whose header names the algorithm `none` or an HMAC algorithm (`HS256`, `HS384`, or `HS512`), with
a distinct reason code for each of the two cases.

### Rules

#### Token algorithms

- **R1** (`verify`, `server`). The service refuses a token whose header names the algorithm `none` with HTTP 401 and the
  reason code `TOKEN_ALG_NONE`.
- **R2** (`verify`, `server`). The service refuses a token signed with `HS256`, `HS384`, or `HS512` with HTTP 401 and
  the reason code `TOKEN_ALG_SYMMETRIC`, whatever keys the JWKS of the issuer holds.

### Implementation notes

Adds no requirement. Read `alg` from the token header and refuse these values before passing the token to `jwx`, so that
each refusal gets its own reason code.

### Alternatives considered

- **A1. Accept HMAC with a shared secret per issuer.** The security review considered and rejected this option. R2
  forbids it.

## Consequences

Negative:

- A token signed with `HS256`, `HS384`, or `HS512` that is accepted today, because the JWKS of its issuer holds the
  symmetric key, gets HTTP 401 after the upgrade (R2). Such an issuer has to change its signing algorithm.
````

### Message to the user

I wrote ADR-0007 as `Proposed`. Set it to `Accepted` once the team signs off.

- **Why was HMAC rejected?** The notes record the rejection but not the reason. Please send it, so that ADR-0007 A1 can state it and the question is not reopened without new facts.
- **Current exposure:** until ADR-0007 R2 is implemented, token-gate accepts HMAC tokens whenever an issuer's JWKS holds a symmetric key. Anyone who can read that key can forge such tokens.
- **Before the upgrade:** check whether any configured issuer signs with HMAC, because its tokens will be refused.
- **Existing records:** I did not have the text of ADR-0001 to ADR-0006, so check them for rules on refusals or reason codes that overlap or conflict with ADR-0007 R1 or ADR-0007 R2.

## Request 3

### File: docs/adr/0007-use-tls-1-2-or-later-for-outgoing-connections.md

````markdown
# Use TLS 1.2 or later for the outgoing connections of token-gate

## Status

Proposed

## Context

token-gate is written in Go and sets no minimum TLS version of its own. It relies on the client default of
`crypto/tls`, which refuses TLS 1.1 and older.

### Premises

- **P1** (R1). Where `tls.Config.MinVersion` is unset, a Go `crypto/tls` client negotiates TLS 1.2 or later. Source: the
  [documentation of `tls.Config`](https://pkg.go.dev/crypto/tls#Config). If a Go release lowers this default, outgoing
  connections that rely on it can use a version that R1 forbids.

## Decision

We will use TLS 1.2 or later for every outgoing TLS connection of token-gate.

### Rules

#### Outgoing connections

- **R1** (`verify`, `server`). Every outgoing TLS connection of token-gate uses TLS 1.2 or later, and a handshake with a
  peer that offers only TLS 1.1 or older fails.

### Implementation notes

Adds no requirement. Leaving `MinVersion` unset meets R1 while P1 holds. Setting it to `tls.VersionTLS12` is another way
to meet R1, and it does not depend on the Go default.
````

### Message to the user

I wrote ADR-0007 as `Proposed`. Set it to `Accepted` once the team signs off.

- **Reliance on the Go default:** ADR-0007 R1 is a rule even though Go already provides the behavior, and ADR-0007 P1 records that dependency. No check of ADR-0007 P1 is listed. A test that connects to a server limited to TLS 1.1, built with the repository's Go toolchain, would cover the default on that path.
- **Layer tags:** I tagged ADR-0007 R1 `verify` and `server`. If token-gate opens TLS connections from code outside `internal/verify` and `internal/server`, add that layer to the rule.
- **Reason for the decision:** the notes give none. If the review had one, such as a platform security requirement, I can add it as the justification.
- **Existing records:** I did not have the text of ADR-0001 to ADR-0006, so check them for a TLS rule that overlaps or conflicts with ADR-0007 R1.
