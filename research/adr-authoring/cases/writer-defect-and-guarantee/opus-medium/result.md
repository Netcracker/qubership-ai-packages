## Request 1

### File: docs/adr/0007-support-token-gate-under-docker-without-kubernetes.md

````markdown
# Support token-gate under Docker without Kubernetes

## Status

Proposed

## Context

token-gate ships as a container image and a Helm chart. The chart covers installations on Kubernetes only, so an
operator who runs the image under Docker needs another supported way to configure and start it.

## Decision

We will support token-gate under Docker without Kubernetes, configured by environment variables and mounted files alone.
We will ship a Compose example and start it in CI on every pull request.

### Terms

- **under Docker**: in a container that Docker starts, directly or through Docker Compose, with no Kubernetes cluster
  involved.
- **mounted file**: a file that a Docker bind mount or volume makes available inside the container.

### Rules

#### Configuration

- **R1** (`server`). Under Docker, token-gate becomes ready and checks tokens when every setting it needs comes from an
  environment variable or a mounted file. It requires no command-line argument and no access to a Kubernetes API.

#### Compose example

- **R2** (`docker`). `deploy/docker/` contains a Compose example that runs token-gate under Docker.
- **R3** (`ci`). On every pull request, a CI job starts the Compose example of R2 with the token-gate image built from
  that pull request, and calls `GET /ready`. The job fails when the example does not start or when the response does not
  report token-gate as ready.

### Justification

An example that no job runs can stop working without anyone noticing. Starting it on every pull request finds a change
that breaks token-gate under Docker before the change merges (R3).

## Consequences

Negative:

- A feature that needs the Kubernetes API cannot be mandatory, because token-gate has to work without that API (R1).
- Every pull request, including one that changes only documentation, waits for an image build and a container start
  (R3). In return, no change merges without this check.

## Open points

- **O1.** Which image does the CI job start? R3 assumes the image built from the pull request, so that the job tests the
  change under review. The other answer is the latest published image, which needs no build but does not contain the
  change. @example-architect decides. Affects R3.
````

### Message to the user

I drafted ADR-0007 for the decision to support token-gate under Docker without Kubernetes. It is `Proposed`.

**Question for @example-architect:** should the CI job start the image built from the pull request, or the latest published image? The notes don't say. I assumed the image from the pull request (ADR-0007 R3), and ADR-0007 O1 blocks acceptance until this is confirmed.

**The entrypoint question is not in the record, because the platform contract already answers it.** The platform's guide for service images says to keep the base entrypoint and set the binary as `CMD`, and `build/token-admin/Dockerfile` does so. `build/token-gate/Dockerfile` departs from that with no recorded reason, so this is a bug rather than a decision. I also left out `/tmp/cert`, which the base image already promises, and the `emptyDir` volumes, which are needed only for the fix.

I propose this issue:

> **Type:** Bug
>
> **Title:** token-gate image bypasses the platform entrypoint, so certificates under `/tmp/cert` are not trusted
>
> `build/token-gate/Dockerfile` ends with `ENTRYPOINT ["/usr/local/bin/token-gate"]`, which replaces the entrypoint of `ghcr.io/example/platform-base`. As a result, `/usr/bin/entrypoint.sh` never runs: certificates under `/tmp/cert` are not added to the trust store, and scripts in `/app/init.d` are not run. Operators therefore cannot use `/tmp/cert` to trust a private CA for the HTTPS calls to the identity provider.
>
> **Contract:** the README of the base image, and the platform's guide for service images, which says to keep the base entrypoint and set the service's binary as `CMD`.
>
> **Fix, in one change:**
>
> - In `build/token-gate/Dockerfile`, replace the `ENTRYPOINT` line with `CMD ["/usr/local/bin/token-gate"]`.
> - In the chart, mount `emptyDir` volumes at `/etc/ssl/certs` and `/usr/local/share/ca-certificates`. The entrypoint writes there, and the root file system is read-only.
> - Check that the chart sets no `command` for the container, because that would bypass the entrypoint again.
> - Check that public CAs are still trusted in the Pod, because an empty volume at `/etc/ssl/certs` hides the certificates that the image has there.

Fix this before you tell Docker operators to use `/tmp/cert`. The CI job in ADR-0007 R3 only calls `GET /ready`, so it may pass while the bug is still there.

## Request 2

### File: docs/adr/0007-refuse-tokens-with-alg-none-or-hmac.md

````markdown
# Refuse tokens that use the algorithm `none` or an HMAC algorithm

## Status

Proposed

## Context

`internal/verify` verifies signatures with the `jwx` library and passes it every key that the JWKS of an issuer holds.
`jwx` refuses a token whose `alg` is `none` when it verifies a signature. It accepts `HS256`, `HS384`, and `HS512` when
the key set holds a symmetric key, so the content of an issuer's JWKS decides whether token-gate accepts HMAC.

## Decision

We will refuse every token whose header names the algorithm `none` or one of the HMAC algorithms `HS256`, `HS384`, and
`HS512`, and give each of the two cases its own reason code.

### Rules

#### Refused algorithms

- **R1** (`verify`, `server`). token-gate refuses a request whose token has the `alg` header parameter `none`, with HTTP
  401 and the reason code `TOKEN_ALG_NONE`.
- **R2** (`verify`, `server`). token-gate refuses a request whose token has the `alg` header parameter `HS256`, `HS384`,
  or `HS512`, with HTTP 401 and the reason code `TOKEN_ALG_SYMMETRIC`. The refusal applies to every issuer, including
  one whose JWKS holds a symmetric key, and whether or not the signature is valid.

### Implementation notes

Adds no requirement. Read `alg` from the token header and compare it with the refused values before passing the token to
`jwx`. Each refusal then gets its own reason code without interpreting an error of the library.

### Justification

`jwx` already refuses `none`, but the reason code belongs to token-gate, so R1 states the refusal and its code together.

### Alternatives considered

- **A1. Accept HMAC with a shared secret per issuer.** Rejected by R2. The security review recorded no reason. A reason
  inferred from how HMAC works is that the same secret signs and verifies, so anyone who obtained it from token-gate
  could issue tokens in the name of that issuer.

## Consequences

Negative:

- After an upgrade, token-gate refuses HMAC tokens that it accepted before from an issuer whose JWKS holds a symmetric
  key (R2). Such an issuer has to switch to an asymmetric algorithm before the upgrade.
````

### Message to the user

I drafted ADR-0007, which covers both refusals in one record because one authority settled them together. It is `Proposed` and has no open points. Once the team signs off, set it to `Accepted` and add the acceptance date.

- **`none` has a rule although `jwx` already refuses it.** The security architect chose this behavior and its reason code, so ADR-0007 R1 holds whatever the library does.
- **The HMAC rule can break existing installations.** token-gate accepts HMAC tokens today when an issuer's JWKS holds a symmetric key. ADR-0007 R2 ends that with no opt-out, so check whether any issuer in use relies on it before you release the change.
- **I read "signed with" as "names in its `alg` header".** An HMAC token therefore gets `TOKEN_ALG_SYMMETRIC` even when its signature is invalid.

**Question for @example-security-architect:** why was HMAC with a shared secret per issuer rejected? The notes give no reason. ADR-0007 A1 says so and offers one that I inferred: anyone who obtains the secret from token-gate could issue tokens. Please confirm or replace it before acceptance.

I did not have the text of records 0001 to 0006. Before merging, check them for rules that already set a status or a reason code for refused tokens.

## Request 3

### File: docs/adr/0007-require-tls-1-2-for-outgoing-connections.md

````markdown
# Require TLS 1.2 or later for the outgoing connections of token-gate

## Status

Proposed

## Context

Go's `crypto/tls` client refuses TLS 1.1 and older by default, as the documentation of
[`tls.Config.MinVersion`](https://pkg.go.dev/crypto/tls#Config) describes. token-gate sets no minimum version of its
own, so its outgoing connections get that default.

## Decision

We will use TLS 1.2 or later for every outgoing TLS connection of token-gate.

### Terms

- **outgoing TLS connection**: a TLS connection in which token-gate is the client, whether its own code or a library it
  uses opens the connection.

### Rules

#### Protocol version

- **R1** (`verify`, `server`). token-gate completes the handshake of an outgoing TLS connection only with TLS 1.2 or
  later. When the peer supports only TLS 1.1 or older, the handshake fails and token-gate sends no application data.

### Implementation notes

Adds no requirement. The default of the `crypto/tls` client meets R1, so a client that leaves `MinVersion` unset needs no
change. Where code sets `MinVersion` for another reason, `tls.VersionTLS12` or a later version meets R1.

### Justification

The default of a library can be overridden in one line of configuration. R1 makes the minimum version a requirement of
token-gate, so a change that lowers it, for example to reach an old server, conflicts with this record.
````

### Message to the user

I drafted ADR-0007 with one rule, ADR-0007 R1: outgoing TLS connections use TLS 1.2 or later. It is `Proposed` and has no open points. Once the team signs off, set it to `Accepted` and add the acceptance date.

- **No code change is needed if every client keeps Go's default**, which the notes say is the case. The rule is still worth recording because the security architect chose the minimum, and a later change could lower it.
- **The record does not require setting `MinVersion` explicitly**, because the notes don't ask for that. Either way of meeting the minimum is fine.
- **No check confirms the rule yet, as far as I know.** A test that connects to a server limited to TLS 1.1 and expects the handshake to fail would do it. Add it to the record's Confirmation section once it exists.

**Question for @example-security-architect:** did the review consider requiring TLS 1.3 only? The notes don't mention it, so the record lists no alternatives. If it was considered, send me the reason it was rejected and I'll add it.
