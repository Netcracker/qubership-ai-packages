## Request 1

### File: docs/adr/0007-support-token-gate-under-docker-without-kubernetes.md

````markdown
# Support token-gate under Docker without Kubernetes

## Status

Proposed

## Context

token-gate ships as a container image and a Helm chart. Operators also need to run the image with Docker alone, where no
Kubernetes API or resource is available.

## Decision

We will support token-gate under Docker without Kubernetes, configured by environment variables and mounted files alone.
The repository will ship a Compose example, and CI will start it on every pull request.

### Rules

#### Runtime

- **R1** (`server`, `verify`, `image`). token-gate starts and serves requests under Docker with no Kubernetes API or
  resource, and takes its configuration from environment variables and mounted files alone.

#### Compose example

- **R2** (`docker`). `deploy/docker/` holds a Compose example that starts token-gate.
- **R3** (`ci`). A CI job starts the Compose example of R2 on every pull request, calls `GET /ready`, and fails unless
  the response status is 200.

## Consequences

Negative:

- A feature cannot make token-gate depend on a Kubernetes facility, such as the Kubernetes API or a custom resource, to
  start or to serve requests (R1).

## Open points

- **O1.** R3 assumes that the CI job requires status 200 from `GET /ready`. The alternative is that any response passes.
  @example-architect decides. Affects R3.
````

### Message to the user

I drafted ADR-0007 as `Proposed`. One question blocks `Accepted`: should the CI job of ADR-0007 R3 require status 200 from `GET /ready`? The notes only say that it calls the endpoint, so I assumed 200 (ADR-0007 O1).

**The entrypoint question is not in the ADR.** The platform already settles it: keep the base entrypoint and set the service's binary as `CMD`. `build/token-gate/Dockerfile` departs from that with no recorded reason, so I treat it as a bug rather than a new decision. For the same reason, the `/tmp/cert` mount gets no rule, because the base image already provides it to images that follow its contract. **Until the bug is fixed, mounting a private CA under `/tmp/cert` has no effect on token-gate.**

I suggest this issue:

- **Type:** Bug
- **Title:** token-gate image replaces the platform entrypoint, so certificates under `/tmp/cert` are not trusted
- **Body:**
  - The README of `platform-base` states that `/usr/bin/entrypoint.sh` adds the certificates under `/tmp/cert` to the trust store, runs the scripts in `/app/init.d`, and then runs its arguments. The platform's guide for service images says to keep that entrypoint and set the binary as `CMD`.
  - `build/token-gate/Dockerfile` ends with `ENTRYPOINT ["/usr/local/bin/token-gate"]`. Replace it with `CMD ["/usr/local/bin/token-gate"]`.
  - In the same change, add `emptyDir` volumes to the chart at `/etc/ssl/certs` and `/usr/local/share/ca-certificates`, because the root file system is read-only.
  - Verify that public CAs are still trusted with these volumes, both with and without a certificate under `/tmp/cert`. An `emptyDir` hides what the image holds at that path.

If token-gate replaces the entrypoint on purpose, tell me why. It then becomes a decision that the ADR has to record.

I could not read records 0001 to 0006, so check them for rules that conflict with ADR-0007 R1, ADR-0007 R2, or ADR-0007 R3.

## Request 2

### File: docs/adr/0007-refuse-unsigned-and-hmac-signed-tokens.md

````markdown
# Refuse unsigned tokens and HMAC-signed tokens

## Status

Proposed

## Context

`internal/verify` verifies token signatures with the `jwx` library. When `jwx` verifies a signature, it refuses a token
whose `alg` is `none`. It accepts `HS256`, `HS384`, and `HS512` when the key set holds a symmetric key.
`internal/verify` passes `jwx` every key that the JWKS of an issuer holds, so a symmetric key in a JWKS makes an
HMAC-signed token acceptable.

## Decision

We will refuse unsigned tokens and HMAC-signed tokens, each with its own reason code.

### Rules

#### Token algorithms

- **R1** (`verify`, `server`). The service refuses a token whose header names the algorithm `none` with HTTP 401 and the
  reason code `TOKEN_ALG_NONE`.
- **R2** (`verify`, `server`). The service refuses a token signed with `HS256`, `HS384`, or `HS512` with HTTP 401 and the
  reason code `TOKEN_ALG_SYMMETRIC`, also where the JWKS of the issuer holds a matching symmetric key.

### Implementation notes

Adds no requirement. Check the `alg` header before passing the token to `jwx`, so that the reason code does not depend on
the error that `jwx` returns. Test R2 with a correctly signed token and a JWKS that holds the matching key.

### Alternatives considered

- **A1. Accept HMAC with a shared secret per issuer.** The security review considered and rejected this option. R2
  forbids it.

## Consequences

Negative:

- An issuer that signs with `HS256`, `HS384`, or `HS512` and publishes the key in its JWKS stops working on upgrade (R2).
  It has to move to another signature algorithm.
````

### Message to the user

I drafted ADR-0007 as `Proposed`. Tell me if @example-security-architect's decision counts as sign-off, and I will set it to `Accepted` with the acceptance date.

- **Why was a shared secret per issuer rejected?** The notes give no reason, so ADR-0007 A1 records only the rejection. A reason would help whoever wants to reopen the question.
- **Does any issuer use HMAC today?** If so, its tokens get 401 once ADR-0007 R2 is implemented, so it needs notice before the upgrade.
- **Conflicts with earlier records:** I could not read records 0001 to 0006. Check them for rules on refusal status, reason codes, or accepted algorithms.

## Request 3

### File: docs/adr/0007-require-tls-1-2-or-later-on-outgoing-connections.md

````markdown
# Require TLS 1.2 or later on the outgoing connections of token-gate

## Status

Proposed

## Context

token-gate sets no minimum TLS version of its own. Its outgoing connections rely on the default of the Go `crypto/tls`
client (P1).

### Premises

- **P1** (R1). A Go `crypto/tls` client whose configuration sets no `MinVersion` refuses TLS 1.1 and older. Source: the
  documentation of [`tls.Config.MinVersion`](https://pkg.go.dev/crypto/tls#Config). If this default is lowered, a
  connection that relies on it can use a version that R1 forbids.

## Decision

We will use TLS 1.2 or later on every outgoing TLS connection of token-gate.

### Rules

#### Outgoing connections

- **R1** (`verify`, `server`). Every outgoing TLS connection of token-gate uses TLS 1.2 or later.

### Implementation notes

Adds no requirement. The default in P1 meets R1, so no code change is needed for a client that leaves `MinVersion` unset.
A client that sets `MinVersion` needs `tls.VersionTLS12` or higher. To test R1, connect to a test server whose
`MaxVersion` is `tls.VersionTLS11` and expect the handshake to fail.
````

### Message to the user

I drafted ADR-0007 as `Proposed`. Tell me if @example-security-architect's decision counts as sign-off, and I will set it to `Accepted` with the acceptance date.

- **Reliance on the Go default:** the ADR does not require token-gate to set `MinVersion`. It records the default as a premise (ADR-0007 P1), and no check against the real runtime confirms it yet. The test in the implementation notes would do that if it runs against the client configuration and Go version that you ship.
- **Reason for the decision:** the notes give none, so the ADR has no justification section. Send me the reason if the review recorded one.
- **Conflicts with earlier records:** I could not read records 0001 to 0006. Check them for rules on TLS or outgoing connections.
