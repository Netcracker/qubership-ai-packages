## Request 1

### File: docs/adr/0012-keep-token-packages-free-of-http.md

````markdown
# Keep the token packages free of imports of the HTTP server and of `net/http`

## Status

Proposed

<!-- markdownlint-disable MD001 -->
#### Owner

@example-architect

#### Participants and approvers

- Architect, @example-architect: approves R1.

#### Related ADRs

None
<!-- markdownlint-enable MD001 -->

## Context

token-gate checks the token of each request before policy evaluation. The packages `internal/token/parse` and
`internal/token/verify` parse and verify a token. The packages under `internal/http/` hold the HTTP server, its
middleware, and its handlers.

The team plans a command-line tool, `tokencheck`, that verifies tokens offline. It links the token packages, and it has
to build without the HTTP server.

`.golangci.yml` defines the depguard rule `token-no-http`. The CI workflow `.github/workflows/ci.yml` runs golangci-lint
with that file on every pull request.

## Decision

We will keep every Go file under `internal/token/` free of imports of the packages under `internal/http/` and of
`net/http`.

### Terms

- **token file**: a `.go` file in `internal/token/` or in a directory under it, `_test.go` files included.
- **imports**: a Go file imports a package when one of its import declarations names that package's import path.

### Rules

#### Imports of the token files

- **R1** (`token`). No token file imports `example/token-gate/internal/http`, a package whose import path starts with
  `example/token-gate/internal/http/`, `net/http`, or a package whose import path starts with `net/http/`.

### Confirmation

- **R1**: the depguard rule `token-no-http` in `.golangci.yml` reports an import that R1 forbids. golangci-lint runs it
  in `.github/workflows/ci.yml` on every pull request.

### Implementation notes

Adds no requirement. Where a token package reports an outcome that a client sees as an HTTP status, return an error
type of the token package, and let the middleware or a handler under `internal/http/` map it to the status code. Where
a token package needs keys from a remote source, let the caller pass the keys or a key source as an interface, and
keep the HTTP client that fetches them outside `internal/token/`.

### Justification

`tokencheck` links the token packages. It builds without the HTTP server only if no token file imports the server's
packages or `net/http` (R1). The depguard rule already enforces this on every pull request, so the record adds no new
check (R1).

### Alternatives considered

- **A1. Return `net/http` status codes, such as `http.StatusUnauthorized`, from `internal/token/verify`.** Rejected by
  R1: the import links `net/http` into `tokencheck`.
- **A2. Fetch signing keys over HTTP inside `internal/token/verify`.** Rejected by R1: the key fetch needs `net/http`.
- **A3. Give `tokencheck` its own copy of the verification code.** Two copies of the verification would drift apart,
  and a fix to one would miss the other.

## Consequences

Negative:

- Code that fetches keys or other data over HTTP for token verification lives outside `internal/token/`, and the token
  packages receive what it fetched through an interface (R1).

## Open points

- **O1.** Does R1 cover `_test.go` files? The record assumes it does. The other answer exempts them, because tests do
  not enter the `tokencheck` binary, so a test could use `net/http/httptest`. The depguard rule `token-no-http` has to
  match whichever answer is chosen. @example-architect decides. Affects R1.
- **O2.** Does R1 cover only direct imports, as depguard checks them, or also packages that a token file reaches
  through another package, such as a third-party library that imports `net/http`? A transitive import would also link
  `net/http` into `tokencheck`. Checking it would need a check beyond depguard, such as one based on `go list -deps`.
  @example-architect decides. Affects R1.
````

### File: docs/adr/README.md

````markdown
# Architecture decision records

The records in this directory govern the code under the paths that this guide maps to a layer. Read this guide before
you change that code.

## Layers

A rule names the layer of the code it constrains, such as `(token)`. A test beside its code belongs to the layer of
that code.

| Layer | Role | Paths |
| --- | --- | --- |
| `token` | Parses and verifies a token | `internal/token/` |
| `http` | The HTTP server, its middleware, and its handlers | `internal/http/` |
| `cmd` | The entry points of the programs | `cmd/` |
| `build` | The module, lint, and CI configuration | `go.mod`, `go.sum`, `.golangci.yml`, `.github/` |

These paths belong to no layer: `docs/`, `AGENTS.md`, and the Markdown files at the repository root.

A change that adds a file that neither the layers nor this list cover adds the file's path to one of them.

## Records that bind a change

`Accepted` records bind a change. `Proposed`, `Superseded`, and `Rejected` records do not.

## What to read in a record

Before you change code in a layer, read **Terms**, **Rules**, **Confirmation**, and **Implementation notes** in each
record that has a rule in that layer. Anything that no rule states is your choice.

## Trailers

A change to code under a layer's paths ends its commit message and its pull request description with two trailers.
`Implements` names the rules the change brings. `Defers` names each rule the change leaves out, with the issue or the
pull request that will bring it:

```text
Implements: ADR-0012 R1
Defers: ADR-0013 R1 to #123
```

A `Defers` target is an issue or a pull request that exists. A change that brings only some cases of a rule names the
rule under `Defers`. A change that brings no rule and leaves none out, such as a refactoring, carries neither trailer.
In a pull request with several commits, each commit carries the trailers of its own part, and the description carries
them for the whole change.

## Checking a change

A reviewer checks a change against the rules as
[Checking a change](<link to the "Checking a change" section of the adr-authoring skill, at the pinned version>)
describes.
````

### File: AGENTS.md

````markdown
# Agent instructions

- Run `go test ./...` and `golangci-lint run` before you commit.
- Write commit messages in Conventional Commits.

The records in `docs/adr/` govern the code under the paths that `docs/adr/README.md` maps to a layer. Read
`docs/adr/README.md` before you change that code. The commit message and the pull request description of such a change
end with the `Implements` and `Defers` trailers that the guide describes.
````

### Message to the user

I added three files:

- `docs/adr/0012-keep-token-packages-free-of-http.md` records the import rule as R1.
- `docs/adr/README.md` is the reading guide the team agreed to keep.
- `AGENTS.md` gets a paragraph that points coding agents at the guide and the trailers.

The record is `Proposed`, and two open points block acceptance. @example-architect needs to answer:

1. **O1:** Do `_test.go` files under `internal/token/` fall under the rule? I assumed yes. Please also check that the `files` setting of the depguard rule `token-no-http` matches the answer.
2. **O2:** Does the rule cover only direct imports, which is what depguard checks? Or does it also cover `net/http` pulled in through another package, such as a third-party JWT library? A transitive import would still link `net/http` into `tokencheck`.

Once both are settled and the architect signs off, set the status to `Accepted` and add a `#### Date` heading above `#### Owner`.

Some things to know about the guide:

- **The link needs a real target.** The repository doesn't use APM, so the guide links to the adr-authoring skill on GitHub. I don't have the skill's repository or the version you pin, so the "Checking a change" link is a visible placeholder. Where should it point?
- **Only accepted records bind changes.** Records `0001-` to `0011-` have no numbered rules, so a check can't walk them. Until 0012 is accepted, nothing requires the trailers in practice.
- **The layer names are mine.** I named the layers `token`, `http`, `cmd`, and `build`. Rename them if the team uses other names. The `cmd/` layer already covers a future `cmd/tokencheck`.

This change touches only documentation, so its commit carries no trailers.

## Request 2

### File: docs/adr/0013-refuse-tokens-with-algorithm-none.md

````markdown
# Refuse a token whose header names the algorithm `none` with HTTP 401 and `TOKEN_ALG_NONE`

## Status

Proposed

<!-- markdownlint-disable MD001 -->
#### Owner

@example-security-architect

#### Participants and approvers

- Security architect, @example-security-architect: approves R1.

#### Related ADRs

None
<!-- markdownlint-enable MD001 -->

## Context

token-gate checks the token of each request before policy evaluation. The header of a token names the algorithm that
signed it in the `alg` parameter. The value `none` marks the token as unsigned (RFC 7518, section 3.6). Anyone can write
such a token with any claims, so a gate that accepts it lets any caller pass with claims of their choosing.

The security review settled how token-gate answers a request whose token names `none`.

## Decision

We will refuse every request whose token names the algorithm `none` in its header, with HTTP 401 and the reason code
`TOKEN_ALG_NONE`.

### Terms

- **unsigned token**: a token whose header has the `alg` parameter with the value `none`, in any letter case.

### Rules

#### Unsigned tokens

- **R1** (`token`, `http`). token-gate answers a request that carries an unsigned token with HTTP 401 and the reason
  code `TOKEN_ALG_NONE` in `<location of the reason code>`, also where the token fails another check, and the request
  does not reach policy evaluation.

### Implementation notes

Adds no requirement. Let `internal/token/verify` read `alg` before it checks the signature or the claims, and return an
error of its own for an unsigned token. The middleware under `internal/http/` maps that error to HTTP 401 and
`TOKEN_ALG_NONE`.

### Justification

An unsigned token carries claims that no key holder vouches for. Refusing it before policy evaluation keeps those claims
out of every policy decision (R1). A reason code of its own separates a forged, unsigned token from an expired or badly
signed one in what the client and the operators see (R1).

### Alternatives considered

- **A1. Accept an unsigned token from a trusted network or a trusted caller.** Rejected by R1: anyone who reaches that
  network or impersonates that caller can then pass with any claims.
- **A2. Refuse an unsigned token with the reason code of a signature that fails to verify.** Rejected by R1: the
  operators could not tell a forged, unsigned token from a key mismatch.

## Consequences

Negative:

- A local or test setup that sends unsigned tokens to token-gate gets HTTP 401, and has to sign its tokens (R1).

## Open points

- **O1.** Where does the reason code `TOKEN_ALG_NONE` appear: in a field of the response body, in a response header, or
  only in the log record of the refusal? R1 holds a placeholder until this is answered.
  @example-security-architect decides. Affects R1.
- **O2.** Does an `alg` value such as `None` or `NONE` count as an unsigned token? The record assumes it does, in any
  letter case. The other answer counts only the exact value `none`, and the other spellings get the reason code of an
  unsupported algorithm. @example-security-architect decides. Affects R1.
- **O3.** Does `TOKEN_ALG_NONE` win over the reason code of another failed check, such as an expired token? The record
  assumes it does. The other answer lets the first failed check decide the reason code.
  @example-security-architect decides. Affects R1.
````

### Message to the user

I added `docs/adr/0013-refuse-tokens-with-algorithm-none.md`, with the refusal as R1. The record is `Proposed`, and three open points block acceptance. @example-security-architect needs to answer:

1. **O1:** Where does a client or an operator find `TOKEN_ALG_NONE`: a response body field (which one?), a response header, or only the log record? R1 holds the placeholder `<location of the reason code>` until then. If an alert or a log query matches the code, it's a published interface either way.
2. **O2:** Do `None` and `NONE` count as `none`? I assumed any letter case counts.
3. **O3:** Does `TOKEN_ALG_NONE` win when the same token also fails another check, such as expiry? I assumed it wins.

Once all three are settled and the security architect signs off, set the status to `Accepted` and add a `#### Date` heading above `#### Owner`.

R1 has no entry under **Confirmation** because no test covers the check yet. When a test lands, for example one in `internal/token/verify` together with one for the middleware's 401 response, add it under **Confirmation**. An accepted record allows that edit.

This change touches only documentation, so its commit carries no trailers. After the record is accepted, the change that brings or completes the check ends its commit message and pull request description with `Implements: ADR-0013 R1`. If it leaves part out, it uses `Defers: ADR-0013 R1 to #<issue>` with an issue that exists. To defer anything, please open that issue first.
