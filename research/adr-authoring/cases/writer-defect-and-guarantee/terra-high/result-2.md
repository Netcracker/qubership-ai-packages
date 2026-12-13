## Request 1

### File: docs/adr/0007-support-docker-deployments.md

````markdown
# Support token-gate under Docker without Kubernetes

## Status

Proposed

### Owner

`example-architect`

### Participants and approvers

- Architect, `example-architect`: approves R1 to R3.

## Context

Token-gate ships as a container image and a Helm chart. Operators may run it under Docker without Kubernetes and
may need to trust a private CA for HTTPS calls to the identity provider.

The README of `ghcr.io/example/platform-base` states that its entrypoint adds certificates in `.crt`, `.cer`, and
`.pem` files under `/tmp/cert` to the container's trust store. It also runs scripts in `/app/init.d` before running
its arguments.

## Decision

We will support token-gate under Docker without Kubernetes, configured through environment variables and mounted
files. We will ship a Compose example and exercise it in CI.

### Rules

#### Docker deployment

- **R1** (`server`, `image`). Token-gate supports running under Docker without Kubernetes using environment
  variables and mounted files alone for configuration.
- **R2** (`docker`). The repository ships a Compose example for running token-gate under Docker.

#### Continuous integration

- **R3** (`ci`). On every pull request, a CI job starts the Compose example and calls `GET /ready` on token-gate.

### Justification

Environment variables and mounted files let operators configure a Docker deployment without Kubernetes resources
(R1). The Compose example gives operators a starting point, and the CI job exercises it on pull requests (R2, R3).

### Alternatives considered

- **A1. Support deployment only through Kubernetes.** Rejected by R1: operators also need to run token-gate under
  Docker without Kubernetes.

## Consequences

Negative:

- The Compose example and its CI job need maintenance alongside the container image.
````

### Message to the user

The platform guide already settles the entrypoint question: service images retain the base entrypoint and put the service binary in `CMD`. The token-gate Dockerfile departs from that contract without a recorded reason.

I propose a **Bug** issue titled **Restore the platform entrypoint for token-gate**. It should replace the binary entrypoint with the base entrypoint and set `token-gate` as `CMD`. It should also add the chart’s `emptyDir` volumes at `/etc/ssl/certs` and `/usr/local/share/ca-certificates`, where the entrypoint needs to write under the chart’s read-only root file system.

The existing ADRs were not provided, so their rules could not be checked for conflicts. Please check ADRs 0001–0006 before accepting this record.

## Request 2

### File: docs/adr/0007-refuse-unsigned-and-hmac-tokens.md

````markdown
# Refuse unsigned and HMAC-signed tokens

## Status

Proposed

### Owner

`example-security-architect`

### Participants and approvers

- Security architect, `example-security-architect`: approves R1 and R2.

## Context

Token-gate checks request tokens before policy evaluation. Signature verification uses `jwx`. The library refuses
`none` during signature verification and accepts `HS256`, `HS384`, and `HS512` when the key set contains a symmetric
key. Token-gate passes the issuer's JWKS keys to the library.

## Decision

We will refuse tokens whose headers name `none`, `HS256`, `HS384`, or `HS512`, with a reason code that distinguishes
`none` from the HMAC algorithms.

### Rules

#### Token algorithms

- **R1** (`server`). When a request token's header names the algorithm `none`, token-gate refuses the request with
  HTTP 401 and reason code `TOKEN_ALG_NONE`.
- **R2** (`server`). When a request token's header names `HS256`, `HS384`, or `HS512`, token-gate refuses the
  request with HTTP 401 and reason code `TOKEN_ALG_SYMMETRIC`.

### Implementation notes

Adds no requirement. The response handling and signature verification can cooperate to distinguish the algorithm
rejections from other verification failures.

### Justification

R1 gives an unsigned token a distinct rejection reason. R2 excludes the HMAC algorithms even when an issuer's JWKS
contains a symmetric key.

### Alternatives considered

- **A1. Accept HMAC tokens with a shared secret per issuer.** Rejected by R2.

## Consequences

Negative:

- An issuer using `HS256`, `HS384`, or `HS512` must use an accepted signing algorithm for its tokens to pass this
  check (R2).

## Open points

- **O1.** Why was a shared secret per issuer rejected: security risk, operational cost, or another reason?
  `example-security-architect` decides. The answer supplies the rationale for R2.
````

### Message to the user

The record is proposed. The reason for rejecting per-issuer HMAC secrets was not included in the notes; open point O1 asks the security architect to supply it before acceptance.

The existing ADRs were not provided, so their rules could not be checked for conflicts. Please check ADRs 0001–0006 before accepting this record.

## Request 3

### File: docs/adr/0007-require-tls-1-2-for-outgoing-connections.md

````markdown
# Require TLS 1.2 or later for outgoing connections

## Status

Proposed

### Owner

`example-security-architect`

### Participants and approvers

- Security architect, `example-security-architect`: approves R1.

## Context

Go's `crypto/tls` client rejects TLS 1.1 and older by default. Token-gate does not set a minimum TLS version of its
own.

## Decision

We will require TLS 1.2 or later for token-gate's outgoing TLS connections.

### Rules

#### Outgoing TLS

- **R1** (`server`). Every outgoing TLS connection made by token-gate negotiates TLS 1.2 or later.

### Justification

The minimum excludes TLS 1.1 and older from outgoing connections (R1).

## Consequences

Negative:

- Token-gate cannot establish a TLS connection to a peer that supports only TLS 1.1 or older (R1).
````

### Message to the user

Go’s present default satisfies the selected minimum, but the rule continues to apply if the default or the TLS client implementation changes.

The existing ADRs were not provided, so their rules could not be checked for conflicts. Please check ADRs 0001–0006 before accepting this record.
