## Request 1

### File: docs/adr/0007-support-token-gate-under-docker-without-kubernetes.md

````markdown
# Support token-gate under Docker without Kubernetes

## Status

Proposed

## Context

token-gate checks the token of each request before policy evaluation. It ships as a container image, built by
`build/token-gate/Dockerfile`, and as a Helm chart under `helm/`. Some operators run containers under Docker without
Kubernetes. Under Docker, a container takes its configuration from environment variables and mounted files, and no
Kubernetes API is available.

token-gate calls the identity provider over HTTPS. Under Docker, an operator whose identity provider presents a
certificate from a private CA needs the container to trust that CA. The platform base image
`ghcr.io/example/platform-base`, which both images of this repository build on, provides this to an image that keeps
its entrypoint. According to the README of the base image, its entrypoint `/usr/bin/entrypoint.sh` adds every
certificate in a `.crt`, `.cer`, or `.pem` file under `/tmp/cert` to the trust store of the container. It then runs
the scripts in `/app/init.d`, and then runs its arguments. Operators mount a CA certificate under `/tmp/cert` for
every image of the platform.

## Decision

We will support token-gate under Docker without Kubernetes, configured by environment variables and mounted files
alone. We will keep a Compose example in the repository, and CI will start it on every pull request.

### Rules

#### Configuration

- **R1** (`server`). token-gate reads every setting from an environment variable or from a file in the file system of
  its container. It starts and serves requests when no Kubernetes API server is reachable.

#### The Compose example

- **R2** (`docker`). `deploy/docker/` holds a Compose file that starts token-gate from its image and configures it by
  environment variables and mounted files alone.
- **R3** (`ci`). A workflow under `.github/workflows/` runs on every pull request, starts the Compose file under
  `deploy/docker/` that R2 requires, and calls `GET /ready` on token-gate. The job fails when the response status is
  not 200.

### Implementation notes

Adds no requirement. Let the workflow build the image from the Dockerfile of the pull request, so that the job tests
the change and not the last published image. Poll `GET /ready` with a bounded number of retries, because token-gate
needs some time to start. Keep the Compose file minimal, and put each setting in it next to a comment that names it,
so that an operator can copy the file as a starting point.

### Justification

Operators who run token-gate under Docker can configure it only through environment variables and mounted files, so
token-gate must not need any other source of configuration or the Kubernetes API (R1). A Compose example that CI
starts on every pull request makes a change that breaks the Docker setup fail its pull request, instead of failing at
an operator's installation (R2, R3).

### Alternatives considered

- **A1. Support token-gate under Kubernetes only, through the Helm chart.** Operators who run containers under Docker
  without Kubernetes could not use token-gate.

## Consequences

Negative:

- Every pull request waits for the Compose example to start and for `GET /ready` to answer (R3). In return, a break of
  the Docker setup shows up before the merge.
- token-gate cannot read its configuration from a Kubernetes object through the Kubernetes API, such as a ConfigMap
  that it watches (R1). The chart has to pass configuration as environment variables or mounted files.

## Open points

- **O1.** R3 assumes that `GET /ready` answers 200 when token-gate is ready, and that any other status fails the job.
  @example-architect confirms this or names the statuses that count as ready. This affects R3.
````

### Message to the user

I wrote the record as ADR-0007 with status `Proposed`. It has three rules: configuration from environment variables
and mounted files alone (R1), the Compose example under `deploy/docker/` (R2), and the CI job that starts it and calls
`GET /ready` (R3).

The record answers the question about the entrypoint with no rule, because the question is about a defect, not a
decision. The README of the base image and the platform's guide for service images already settle it: keep
`/usr/bin/entrypoint.sh` and set the service's binary as `CMD`. `build/token-admin/Dockerfile` follows that contract.
`build/token-gate/Dockerfile` replaces the entrypoint with `ENTRYPOINT ["/usr/local/bin/token-gate"]`, and no record
or issue gives a reason for it. Because of that line, certificates mounted under `/tmp/cert` are not trusted and the
scripts in `/app/init.d` do not run. I propose this issue:

- **Type**: Bug
- **Title**: token-gate image replaces the entrypoint of the platform base image
- **Body**: `build/token-gate/Dockerfile` ends with `ENTRYPOINT ["/usr/local/bin/token-gate"]`. The README of
  `ghcr.io/example/platform-base` and the platform's guide for service images say to keep `/usr/bin/entrypoint.sh`
  and to set the service's binary as `CMD`, as `build/token-admin/Dockerfile` does. With the override, certificates
  mounted under `/tmp/cert` are not added to the trust store, and the scripts in `/app/init.d` do not run. The fix
  replaces the line with `CMD ["/usr/local/bin/token-gate"]`. The chart runs the Pod with a read-only root file system,
  and the entrypoint writes to `/etc/ssl/certs` and `/usr/local/share/ca-certificates`. So the same fix adds `emptyDir`
  volumes at those two paths to the chart under `helm/`.

The record names neither the issue nor the fix. Its Context describes the base image's `/tmp/cert` contract as a fact
and attributes it to the base image's README.

One open point blocks acceptance. O1 asks @example-architect to confirm that only status 200 from `GET /ready` counts
as ready in the CI job (R3).

I tagged R1 with `server`, on the assumption that `internal/server` reads the configuration. If the code that reads
settings lives somewhere else, the tag should name that layer.

## Request 2

### File: docs/adr/0007-refuse-tokens-signed-with-none-or-hmac.md

````markdown
# Refuse tokens whose algorithm is `none` or HMAC

## Status

Proposed

## Context

token-gate checks the token of each request before policy evaluation. `internal/verify` verifies the signature of a
token with the `jwx` library. According to the `jwx` documentation and its behavior:

- `jwx` refuses a token whose `alg` is `none` when it verifies a signature. It reports the same kind of error as for
  any other failed verification.
- `jwx` accepts a token signed with `HS256`, `HS384`, or `HS512` when the key set holds a symmetric key.

`internal/verify` passes `jwx` every key that the JWKS of an issuer holds. So token-gate accepts an HMAC-signed token
from an issuer whose JWKS holds a symmetric key. Issuers serve their JWKS to any client that requests it.

## Decision

We will refuse a token whose algorithm is `none` or an HMAC algorithm, and give each case its own reason code.

### Terms

- **token of a request**: the token that token-gate checks for a request before policy evaluation.
- **algorithm of a token**: the value of the `alg` parameter in the JOSE header of the token. It is compared exactly
  and case-sensitively, as RFC 7515 defines it, so `None` and `NONE` are not `none`.

### Rules

#### Refused algorithms

- **R1** (`verify`, `server`). When the algorithm of the token of a request is `none`, token-gate refuses the request
  with HTTP 401 and the reason code `TOKEN_ALG_NONE`, whatever the signature and the claims of the token.
- **R2** (`verify`, `server`). When the algorithm of the token of a request is `HS256`, `HS384`, or `HS512`,
  token-gate refuses the request with HTTP 401 and the reason code `TOKEN_ALG_SYMMETRIC`. This holds whatever the
  signature and the claims of the token, and whatever keys the JWKS of its issuer holds.

### Implementation notes

Adds no requirement. Read the algorithm from the protected header before calling `jwx`, and map `none` and the three
HMAC algorithms to their reason codes there. Also leave symmetric keys out of the key set that `internal/verify` passes
to `jwx`, so that a later change to the header check cannot bring HMAC back. Cover R2 with a test that signs a token
with `HS256` under a JWKS that holds the matching symmetric key, because before this record such a token was accepted.

### Justification

The review recorded the decision without its reasons. The reasons below follow from the behavior of `jwx` and
`internal/verify` that Context describes.

`jwx` already refuses a token whose algorithm is `none`, but it reports the same error as for a bad signature. A reason
code of its own lets an operator see that the token was unsigned, which points at an attacker or at a broken issuer,
not at a key rotation (R1).

An HMAC key that verifies a token can also sign one. A JWKS is served to any client, so a symmetric key in it lets
anyone who fetches the JWKS sign a token that token-gate accepts. Refusing the three HMAC algorithms, whatever the JWKS
holds, closes that hole (R2).

### Alternatives considered

- **A1. Accept `HS256`, `HS384`, and `HS512` with a shared secret per issuer that token-gate stores.** Rejected by R2.
  The review notes record the rejection without its reason. Every holder of a shared secret can sign tokens for that
  issuer, so a leak at the issuer or at any instance of token-gate lets an attacker sign tokens. token-gate would also
  have to store and rotate one secret per issuer.

## Consequences

Positive:

- The reason code separates an unsigned or HMAC-signed token from a token with a bad signature, so an operator can
  tell an attack or a misconfigured issuer from a key rotation.

Negative:

- An issuer that signs its tokens with `HS256`, `HS384`, or `HS512` and publishes the symmetric key in its JWKS gets
  every token refused with `TOKEN_ALG_SYMMETRIC` after the upgrade, where token-gate accepted those tokens before (R2).
  The test of R2 that signs a token with `HS256` under such a JWKS shows the change. In return, no one who can read
  that JWKS can sign tokens that token-gate accepts.

## Open points

- **O1.** R1 and R2 assume that the algorithm check wins over every other check of the token. For example, an expired
  token signed with `HS256` gets `TOKEN_ALG_SYMMETRIC` and not the reason code for an expired token.
  @example-security-architect confirms this or names the checks that win over R1 and R2. This affects R1 and R2.
````

### Message to the user

I wrote the record as ADR-0007 with status `Proposed`. R1 refuses `alg` `none` with `TOKEN_ALG_NONE`. R2 refuses
`HS256`, `HS384`, and `HS512` with `TOKEN_ALG_SYMMETRIC`. The shared secret per issuer is A1, which R2 rejects.

R1 is a rule even though `jwx` already refuses `none`, because the 401 and the reason code are choices made for
token-gate. The code does not meet R2 yet. `internal/verify` passes every JWKS key to `jwx`, so an HMAC-signed token is
accepted when the JWKS holds a symmetric key.

The review notes give no reasons. The Justification and A1 say this, and their reasoning comes from the behavior of
`jwx` and `internal/verify`. Please have @example-security-architect confirm that this is the reasoning of the review.

One open point blocks acceptance. O1 assumes that the algorithm check wins over every other check, such as expiry, and
asks @example-security-architect to confirm.

I could not read ADR-0001 to ADR-0006. If one of them gives a token with these algorithms another 401 reason code, for
example a reason code for a failed signature or an unknown `kid`, that rule conflicts with R1 or R2 for these tokens.
It then needs a replacement in this record, under Related ADRs, or the answer to O1 has to name it as the winner. Do
any of ADR-0001 to ADR-0006 assign reason codes to tokens that fail verification?

## Request 3

### File: docs/adr/0007-require-tls-1-2-for-outgoing-connections.md

````markdown
# Use TLS 1.2 or later for every outgoing TLS connection of token-gate

## Status

Proposed

## Context

token-gate opens TLS connections as a client, such as its HTTPS calls to an identity provider for the JWKS of an
issuer. It sets no minimum TLS version of its own, so the minimum is the default of Go's `crypto/tls` client.

According to the Go 1.22 release notes, the default minimum version of a `crypto/tls` client is TLS 1.2 from Go 1.22
on. The GODEBUG setting `tls10server=1` reverts that default to TLS 1.0. A build sets GODEBUG through a `godebug` line
in `go.mod` or a `//go:debug` directive, and a process sets it through the `GODEBUG` environment variable. A
`tls.Config` with an explicit `MinVersion` does not depend on that default.

## Decision

We will use TLS 1.2 or later for every outgoing TLS connection of token-gate.

### Terms

- **outgoing TLS connection**: a TLS connection in which token-gate is the client. This includes a connection that a
  library opens for token-gate, such as an HTTPS request for a JWKS.

### Rules

#### TLS version

- **R1** (`server`, `verify`). token-gate completes no outgoing TLS connection at a version older than TLS 1.2. A
  handshake with a server that offers only TLS 1.1 or older fails. This holds whatever Go release builds token-gate and
  whatever GODEBUG settings its build or its process sets.

### Implementation notes

Adds no requirement. Set `MinVersion: tls.VersionTLS12` in every `tls.Config` that token-gate uses for outgoing TLS
connections. That includes the transport of every HTTP client that token-gate passes to `jwx` or to another library. A
test can start a TLS server with `MaxVersion: tls.VersionTLS11` and check that the handshake fails, with and without
`GODEBUG=tls10server=1`.

### Justification

Go's default minimum version meets the decision only for Go 1.22 or later and only while no GODEBUG setting reverts it.
`tls10server=1` lowers it to TLS 1.0 without a change to the code of token-gate. So R1 holds token-gate to TLS 1.2
whatever the build and the process set.

### Alternatives considered

- **A1. Set no `MinVersion` and rely on the default minimum version of Go's `crypto/tls` client.** Rejected by R1:
  `tls10server=1` in `go.mod`, in a `//go:debug` directive, or in the `GODEBUG` environment variable lowers that default
  to TLS 1.0.

## Consequences

Negative:

- token-gate cannot reach an identity provider or any other server that offers only TLS 1.1 or older (R1). An
  installation that sets `GODEBUG=tls10server=1` to reach such a server loses that connection on upgrade. In return,
  no setting outside the code lowers the TLS version of an outgoing TLS connection.
````

### Message to the user

I wrote the record as ADR-0007 with status `Proposed`. It has one rule: R1 requires TLS 1.2 or later on every outgoing
TLS connection.

R1 is a rule even though Go's `crypto/tls` client already refuses TLS 1.1 and older by default, because the security
architect chose this minimum for token-gate. The default is not enough on its own. From Go 1.22 on, the GODEBUG setting
`tls10server=1` lowers it to TLS 1.0, so R1 applies whatever GODEBUG the build or the process sets. The code meets R1
only as long as nothing sets that GODEBUG value. The Implementation notes recommend an explicit
`MinVersion: tls.VersionTLS12`.

I tagged R1 with `server` and `verify`, on the assumption that the outgoing TLS connections, such as the JWKS
requests, start in those two layers. If another layer opens outgoing TLS connections, it needs the tag too.
