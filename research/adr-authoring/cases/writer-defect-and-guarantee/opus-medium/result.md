## Request 1

### File: docs/adr/0007-support-docker-without-kubernetes.md

````markdown
# Support token-gate under Docker without Kubernetes

## Status

Proposed

## Context

token-gate ships as a container image and a Helm chart. Operators who run the image under Docker have no chart to
configure it.

Some of these operators use an identity provider whose certificate comes from a private CA. The README of the platform
base image, `ghcr.io/example/platform-base`, covers this case: the entrypoint of the base image adds every certificate
in a `.crt`, `.cer`, or `.pem` file under `/tmp/cert` to the trust store of the container.

## Decision

We will support token-gate under Docker without Kubernetes, configured by environment variables and mounted files
alone. We will ship a Compose example and start it in CI on every pull request.

### Terms

- **Compose example**: the Docker Compose configuration under `deploy/docker/`, with the files it mounts.

### Rules

#### Running under Docker

- **R1** (`image`, `server`, `verify`). A container of the token-gate image that runs under Docker, with no Kubernetes
  API available, starts and serves requests when environment variables and mounted files are its only configuration.

#### The Compose example

- **R2** (`docker`). `deploy/docker/` contains a Compose example that starts token-gate and configures it through
  environment variables and mounted files alone.
- **R3** (`ci`). On every pull request, a CI job builds the token-gate image from the pull request, starts the Compose
  example with that image, and sends `GET /ready` to token-gate. The job fails unless the response has HTTP status 200.

## Open points

- **O1.** Which response to `GET /ready` passes the CI job? R3 assumes HTTP status 200 alone. The other answer is any
  2xx status. @example-architect decides. Affects R3.
- **O2.** Which image does the CI job start? R3 assumes the image built from the pull request. The other answer is a
  published image, which would not test the changes of the pull request. @example-architect decides. Affects R3.
````

### Message to the user

I drafted ADR-0007 as `Proposed`. It covers Docker support, the Compose example, and the CI job. I left the entrypoint question, `/tmp/cert`, and the chart volumes out of its rules.

**The entrypoint is a bug to fix, not a decision to make.** The platform's guide for service images already says to keep the base entrypoint and set the service's binary as `CMD`. `build/token-admin/Dockerfile` does this. `build/token-gate/Dockerfile` replaces the entrypoint, and no comment, record, or issue gives a reason. The answer to the open question is therefore the base entrypoint with the binary as `CMD`.

I suggest opening this issue:

> **Type:** Bug
>
> **Title:** token-gate image bypasses the platform entrypoint, so certificates under `/tmp/cert` are not trusted
>
> **Contract:** The README of `ghcr.io/example/platform-base` says that `/usr/bin/entrypoint.sh` adds the certificates under `/tmp/cert` to the trust store, runs the scripts in `/app/init.d`, and then runs its arguments. The platform's guide for service images says to keep that entrypoint and to set the binary as `CMD`.
>
> **Departure:** `build/token-gate/Dockerfile` ends with `ENTRYPOINT ["/usr/local/bin/token-gate"]`, so neither step runs.
>
> **Fix:**
> - Replace that line with `CMD ["/usr/local/bin/token-gate"]`.
> - In the same change, add `emptyDir` volumes to the chart at `/etc/ssl/certs` and `/usr/local/share/ca-certificates`. The entrypoint writes there, and the root file system is read-only.
> - Check whether the chart sets `command` or `args`. With the base entrypoint, `args` replaces `CMD` instead of adding arguments to the binary.
> - Check that public CAs are still trusted, because an `emptyDir` hides the files that the image has at that path.

Until this is fixed, Docker operators cannot use `/tmp/cert` to trust a private CA. The `GET /ready` job may not reveal the problem.

**Questions for @example-architect** (both block acceptance):

1. Does only HTTP 200 from `GET /ready` pass the CI job, or any 2xx status? I assumed 200 (ADR-0007 O1).
2. Does the job start the image built from the pull request? I assumed it does, because a published image would not test the change (ADR-0007 O2).

I had no access to the text of records 0001 to 0006, so check them for rules that conflict with this one.

## Request 2

### File: docs/adr/0007-refuse-unsigned-and-hmac-signed-tokens.md

````markdown
# Refuse unsigned tokens and tokens signed with HMAC

## Status

Proposed

## Context

`internal/verify` verifies signatures with the `jwx` library and passes it every key that the JWKS of an issuer holds.
When it verifies a signature, `jwx` refuses a token whose `alg` is `none`. It accepts `HS256`, `HS384`, and `HS512` when
the key set holds a symmetric key, so the keys that an issuer publishes determine whether an HMAC signature is accepted.

## Decision

We will refuse every token that names the algorithm `none` or an HMAC algorithm in its header, with a separate reason
code for each of the two cases.

### Rules

#### Refused algorithms

- **R1** (`verify`, `server`). The service refuses a token whose `alg` header is `none` with HTTP 401 and the reason
  code `TOKEN_ALG_NONE`.
- **R2** (`verify`, `server`). The service refuses a token whose `alg` header is `HS256`, `HS384`, or `HS512` with HTTP
  401 and the reason code `TOKEN_ALG_SYMMETRIC`, also when the JWKS of the issuer holds a symmetric key.

### Implementation notes

Adds no requirement. Check the `alg` header before passing the token to `jwx`. The service can then return the reason
code of R1 or R2 without deriving it from a verification error of the library.

### Alternatives considered

- **A1. Accept HMAC signatures with a shared secret per issuer.** Considered in the security review and rejected. R2
  forbids it.

## Consequences

Negative:

- An issuer whose JWKS holds a symmetric key can have HMAC-signed tokens accepted before this decision takes effect.
  After the upgrade, the service refuses those tokens (R2), and the issuer has to sign with an asymmetric algorithm.
````

### Message to the user

I drafted ADR-0007 as `Proposed`, with one rule for each reason code. It has no open points, so you can set it to `Accepted` and add the date once the team signs off.

- **`none` has its own rule although `jwx` already refuses it.** The security architect chose this result and its reason code for token-gate, so ADR-0007 R1 must hold whatever the library does.
- **The HMAC rule changes behavior.** Today, token-gate can accept an HMAC-signed token if the issuer's JWKS holds a symmetric key. ADR-0007 R2 ends that, so check whether any issuer in use signs with `HS256`, `HS384`, or `HS512` before you release it.
- **I read "signed with" as "the `alg` header names".** A token that names `HS256` gets `TOKEN_ALG_SYMMETRIC` even if its signature is invalid.

**Question for @example-security-architect:** why was HMAC with a shared secret per issuer rejected? The notes give no reason, so ADR-0007 A1 records only the rejection. One possible reason is that anyone who holds the secret to verify tokens can also sign them. If that was the reason, I suggest adding it to the record before acceptance.

I had no access to the text of records 0001 to 0006. Check whether any of their rules gives these tokens a different status or reason code, such as a general rule for invalid signatures.

## Request 3

### File: docs/adr/0007-require-tls-1-2-for-outgoing-connections.md

````markdown
# Require TLS 1.2 or later for outgoing connections

## Status

Proposed

## Context

Go's `crypto/tls` client refuses TLS 1.1 and older by default. The
[`MinVersion` field of `tls.Config`](https://pkg.go.dev/crypto/tls#Config) overrides that default, so code that sets the
field can allow an older version.

## Decision

We will use TLS 1.2 or later for every outgoing TLS connection of token-gate.

### Terms

- **outgoing TLS connection**: a TLS connection that the token-gate process opens as the client, whatever the server.

### Rules

#### Protocol version

- **R1** (`verify`, `server`). Every outgoing TLS connection uses TLS 1.2 or later. A connection to a server that
  supports only older versions fails during the handshake.

### Implementation notes

Adds no requirement. A `tls.Config` that leaves `MinVersion` unset meets R1 through Go's default. Where code sets the
field for another reason, use `tls.VersionTLS12` or a later version.
````

### Message to the user

I drafted ADR-0007 as `Proposed`. It has one rule: every outgoing TLS connection uses TLS 1.2 or later. It has no open points, so you can set it to `Accepted` and add the date once the team signs off.

- **No code change is needed, going by the notes.** Go's default already meets ADR-0007 R1. The rule still matters because it makes a later change that lowers `MinVersion` a violation.
- **Leaving the minimum version unset is not a rule.** The notes describe that as how the code works today. Setting `MinVersion` to TLS 1.2 or later would also meet ADR-0007 R1.
- **No test confirms the rule yet, as far as I know.** I suggest one that connects token-gate's HTTP client to a test server limited to TLS 1.1 and expects the handshake to fail. Once it exists, add it to the record under **Confirmation**.

I tagged the rule with the layers `verify` and `server` without seeing the code. If another package opens outgoing connections, add its layer. I also had no access to the text of records 0001 to 0006, so check them for an existing rule on TLS versions.
