## Request 1

### File: docs/adr/0007-support-token-gate-under-docker.md

````markdown
# Support token-gate under Docker without Kubernetes

## Status

Proposed

## Context

token-gate ships as a container image and a Helm chart. The chart installs it on Kubernetes only, so an operator who
runs containers with Docker alone cannot use the chart.

## Decision

We will support token-gate under Docker without Kubernetes, configured by environment variables and mounted files alone,
and we will test a Compose example of that setup on every pull request.

### Rules

#### Configuration

- **R1** (`server`, `verify`). In a Docker container without Kubernetes, token-gate takes every setting from an
  environment variable or a mounted file, and from no other source, such as a command-line argument or the Kubernetes
  API.

#### Compose example

- **R2** (`docker`). `deploy/docker/` holds a Compose example that runs token-gate without Kubernetes.
- **R3** (`ci`). On every pull request, a CI job starts the Compose example in `deploy/docker/` and calls `GET /ready`
  on token-gate. The job fails unless the response has a 2xx status.

### Implementation notes

Adds no requirement. Build the token-gate image from the pull request's checkout in the CI job, so that the job tests
the change under review rather than a published image. Poll `GET /ready` until a deadline, because the container needs
time to start.

## Consequences

Negative:

- A feature that takes its settings from the Kubernetes API also needs an environment variable or a mounted file for
  Docker (R1). In return, operators can run every feature of token-gate without a cluster.

## Open points

- **O1.** Which response to `GET /ready` passes the CI job: any 2xx status, as R3 assumes, or exactly 200?
  @example-architect decides. Affects R3.
````

### Message to the user

I wrote ADR-0007 as `Proposed`. It covers Docker support, the Compose example, and the CI job. I left the entrypoint, `/tmp/cert`, and the `emptyDir` volumes out of it.

**The entrypoint question is already settled.** The platform's guide for service images says to keep the base entrypoint and set the binary as `CMD`. `build/token-admin/Dockerfile` does that. `build/token-gate/Dockerfile` overrides the entrypoint, and no comment, record, or issue explains why. That makes it a bug to fix, not a decision to record. I propose this issue:

> **Type:** Bug
>
> **Title:** token-gate image bypasses the platform entrypoint and ignores certificates in `/tmp/cert`
>
> **Contract:** The entrypoint of `ghcr.io/example/platform-base`, `/usr/bin/entrypoint.sh`, adds the certificates under `/tmp/cert` to the trust store, runs the scripts in `/app/init.d`, and then runs its arguments. The platform's guide says to keep that entrypoint and set the service's binary as `CMD`.
>
> **Actual:** `build/token-gate/Dockerfile` ends with `ENTRYPOINT ["/usr/local/bin/token-gate"]`, so neither step runs. A private CA mounted under `/tmp/cert` is not trusted.
>
> **Fix:**
> - Replace that line with `CMD ["/usr/local/bin/token-gate"]`.
> - In the same change, add `emptyDir` volumes to the chart at `/etc/ssl/certs` and `/usr/local/share/ca-certificates`. The entrypoint writes there, and the root file system is read-only.
>
> **Check:**
> - The public CAs are still trusted with the volumes in place, because an empty volume hides the files that the image has at that path.
> - Nothing passes bare arguments to the container. After the fix they replace `CMD` instead of being appended to the binary.

Until this is fixed, Docker operators cannot trust a private CA through `/tmp/cert`, so I would fix it before announcing Docker support.

Questions:

1. Should the CI job accept any 2xx status from `GET /ready`, or only 200? I assumed any 2xx. This is ADR-0007 O1, and it blocks `Accepted`.
2. Does token-gate have a setting that only a command-line argument or the Kubernetes API can supply? If so, it needs an environment variable or a file to meet ADR-0007 R1.
3. What prompted Docker support? The notes give no reason, and one sentence in **Context** would help later maintainers.

I did not have the text of records 0001 to 0006, so please check them for rules on configuration sources or CI jobs that conflict with this one.

## Request 2

### File: docs/adr/0007-refuse-unsigned-and-hmac-tokens.md

````markdown
# Refuse tokens that use the algorithm `none` or an HMAC algorithm

## Status

Proposed

## Context

A token names its signature algorithm in the `alg` header parameter. `internal/verify` verifies signatures with the
`jwx` library, which treats the two kinds of token differently:

- `jwx` refuses a token whose `alg` is `none` when it verifies a signature.
- `jwx` accepts `HS256`, `HS384`, and `HS512` when the key set holds a symmetric key. When this record was written,
  `internal/verify` passed it every key in the JWKS of an issuer, so a symmetric key in a JWKS was enough for token-gate
  to accept HMAC tokens.

## Decision

We will refuse every token that names the algorithm `none` or an HMAC algorithm, with a separate reason code for each of
the two cases.

### Rules

#### Refused algorithms

- **R1** (`verify`, `server`). token-gate refuses a token whose `alg` header parameter is `none` with HTTP 401 and the
  reason code `TOKEN_ALG_NONE`.
- **R2** (`verify`, `server`). token-gate refuses a token whose `alg` header parameter is `HS256`, `HS384`, or `HS512`
  with HTTP 401 and the reason code `TOKEN_ALG_SYMMETRIC`. The refusal applies to every issuer, including one whose JWKS
  holds a symmetric key, and to an existing installation from its upgrade on.

### Implementation notes

Adds no requirement. Check `alg` before passing the token to `jwx`, so that each case gets its own reason code instead of
a general verification error.

### Alternatives considered

- **A1. Accept HMAC tokens with a shared secret per issuer.** Rejected by R2.

## Consequences

Negative:

- An issuer that signs with HMAC and publishes a symmetric key in its JWKS has its tokens refused after the upgrade,
  although token-gate accepted them before (R2). It has to move to an asymmetric algorithm. In return, a symmetric key
  in a JWKS no longer makes token-gate accept HMAC tokens.
````

### Message to the user

I wrote ADR-0007 as `Proposed`, with one rule for each reason code.

- **`none` (ADR-0007 R1):** `jwx` already refuses these tokens. The rule makes the refusal a decision of this service and fixes the status and the reason code.
- **HMAC (ADR-0007 R2):** this changes behavior. token-gate accepts these tokens today when an issuer's JWKS holds a symmetric key, and the upgrade breaks any issuer that relies on that. The record lists this as a negative consequence.

I read "signed with `HS256`, `HS384`, or `HS512`" as "the token's `alg` header names one of them". A token with an invalid HMAC signature therefore also gets `TOKEN_ALG_SYMMETRIC`.

Questions:

1. Why was HMAC with a shared secret per issuer rejected? The notes give no reason, so ADR-0007 A1 only cites the rule. A likely reason is that a shared secret can sign tokens as well as verify them, so anyone who obtains it from token-gate could issue tokens as that issuer. If @example-security-architect confirms this, I will add it.
2. Does any issuer in use sign with HMAC? The notes mention no transition period, so ADR-0007 R2 applies in full from the upgrade.

I did not have the text of records 0001 to 0006. Please check them for rules on accepted algorithms, refusal statuses, or reason codes, because a conflicting rule in an accepted record would have to be named as replaced.

## Request 3

### File: docs/adr/0007-require-tls-1-2-for-outgoing-connections.md

````markdown
# Require TLS 1.2 or later for outgoing connections

## Status

Proposed

## Context

Go's `crypto/tls` client refuses TLS 1.1 and older by default, as the documentation of
[`tls.Config`](https://pkg.go.dev/crypto/tls#Config) describes under `MinVersion`. When this record was written,
token-gate set no minimum version of its own, so its minimum was the default of the Go version it was built with.

## Decision

We will use TLS 1.2 or later for every outgoing TLS connection of token-gate.

### Rules

#### Outgoing connections

- **R1** (`verify`, `server`). Every outgoing TLS connection of token-gate uses TLS 1.2 or later. When the remote server
  supports only TLS 1.1 or older, the handshake fails and token-gate sends no application data.

### Implementation notes

Adds no requirement. A `tls.Config` that leaves `MinVersion` unset meets R1 through Go's default. A test that connects
token-gate's client to a server limited to TLS 1.1, and expects the handshake to fail, detects both a changed default and
a `MinVersion` set too low.

## Consequences

Negative:

- token-gate cannot connect to an identity provider that supports only TLS 1.1 or older (R1). In return, none of its
  outgoing traffic uses those older versions.
````

### Message to the user

I wrote ADR-0007 as `Proposed`, with one rule: every outgoing TLS connection of token-gate uses TLS 1.2 or later.

The code already meets ADR-0007 R1 through Go's default, so the record requires no code change and an upgrade changes nothing for operators. The rule is still worth recording, because it makes the minimum a decision of this service. A later change that sets a lower `MinVersion` would violate it.

- **Setting `MinVersion`:** the notes do not say that token-gate must set it explicitly, so the record leaves that to the implementer.
- **Test:** you mentioned no test for this, so the record has no **Confirmation** section. I recommend a test against a server limited to TLS 1.1, and the implementation notes describe it. Once it exists, it can be listed under **Confirmation**, even after the record is accepted.
- **Scope:** the rule covers token-gate only, as in the notes, and not token-admin.

I did not have the text of records 0001 to 0006, so please check them for an existing rule on TLS versions.
