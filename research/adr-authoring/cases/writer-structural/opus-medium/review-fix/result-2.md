## Request 1

### File: docs/adr/0012-token-packages-without-http.md

````markdown
# Keep the token packages free of imports of the HTTP server and of `net/http`

## Status

Proposed

<!-- markdownlint-disable MD001 -->
#### Owner

@example-architect

#### Participants and approvers

- Architect, @example-architect: approves R1 and R2.

#### Related ADRs

None
<!-- markdownlint-enable MD001 -->

## Context

The packages under `internal/token/` parse and verify the token of each request. The HTTP server, its middleware, and
its handlers are under `internal/http/`. We plan a command-line tool, `tokencheck`, that verifies tokens offline.

Go links into a binary every package that its main package imports, directly or through other packages. A token package
that imports the HTTP server or `net/http` therefore brings that code into `tokencheck`.

### Goals

- **G1**. Let `tokencheck` build from the token packages without the HTTP server.

## Decision

We will keep every package under `internal/token/` free of imports of the packages under `internal/http/` and of
`net/http`.

### Terms

- **token package**: a Go package whose directory is `internal/token/` or a directory under it.
- **HTTP server package**: a Go package whose import path is `example/token-gate/internal/http` or starts with
  `example/token-gate/internal/http/`.
- **standard HTTP package**: the Go package `net/http`, or a package whose import path starts with `net/http/`, such as
  `net/http/httptest`.
- **imports**: a package imports another package when a Go file in its directory, a `_test.go` file included, names the
  other package in an import declaration. O1 and O2 ask whether this extent is the right one.

### Rules

#### Imports of the token packages

- **R1** (`token`). No token package imports an HTTP server package.
- **R2** (`token`). No token package imports a standard HTTP package.

### Confirmation

- **R1**: the depguard rule `token-no-http` in `.golangci.yml` reports an import of an HTTP server package by a token
  package. The workflow `.github/workflows/ci.yml` runs golangci-lint on every pull request.
- **R2**: the same depguard rule reports an import of a standard HTTP package by a token package.

### Implementation notes

Adds no requirement. Where a token package has to report a failure that the HTTP server turns into a status code, return
an error defined in the token package, and let the middleware under `internal/http/` map that error to the status code.
The middleware takes the token out of the request before it calls a token package, so the token packages take and return
no `net/http` types.

### Justification

R1 keeps the HTTP server under `internal/http/` out of `tokencheck` (G1). `net/http` contains Go's HTTP server as well as
its client and its types. R2 keeps all of that out of `tokencheck`, also where a token package uses only a constant or a
type from it (G1).

### Alternatives considered

- **A1. Let a token package import `net/http` for a constant or a type, such as `http.StatusUnauthorized` or
  `http.Header`, as long as it starts no server.** Rejected by R2: the import links `net/http`, server included, into
  `tokencheck` (G1).

## Consequences

Negative:

- A token package cannot accept or return `net/http` types, such as `*http.Request` or `http.Header` (R2). The HTTP
  middleware has to convert a request into the inputs of the token packages before it calls them. In return, `tokencheck`
  and the server run the same parsing and verification code (G1).

## Open points

- **O1.** Do R1 and R2 also forbid an indirect import, such as a token package that imports another package of this
  module or a third-party package that in turn imports an HTTP server package or `net/http`? Answers: (a) no, only
  the import declarations of the token package count, which is what the depguard rule checks and what this record
  assumes; (b) yes, any package on the import path counts. Answer (b) needs an additional check, such as a CI step that
  runs `go list -deps` on the token packages. Under answer (a), an indirect import still links the HTTP server into
  `tokencheck`. @example-architect decides. Affects R1 and R2.
- **O2.** Do R1 and R2 cover `_test.go` files? Answers: (a) yes, every Go file in a token package's directory, which this
  record assumes; (b) no, only the files that `go build` compiles. `tokencheck`'s build reads no test files, so answer
  (b) is enough for G1, and answer (a) also forbids a test that uses `net/http/httptest`. Which answer the depguard rule
  `token-no-http` enforces depends on its `files` setting. @example-architect decides. Affects R1 and R2.
````

### File: docs/adr/README.md

````markdown
# Architecture decision records

This directory holds the architecture decision records (ADRs) of token-gate. From `0012-` on, a record states its
requirements as numbered rules, and each rule names the layer of code it constrains.

## Layers

| Layer | Role | Paths |
| --- | --- | --- |
| `token` | Parses and verifies tokens | `internal/token/` |
| `http` | The HTTP server, its middleware, and its handlers | `internal/http/` |
| `cmd` | The entry points of the programs | `cmd/` |
| `build` | The Go module, the linter settings, and CI | `go.mod`, `go.sum`, `.golangci.yml`, `.github/` |

A test beside its code belongs to the layer of that code. `docs/` and `AGENTS.md` belong to no layer. A change that adds
a file outside every path in this section adds the file's path to a layer or to the list of paths that belong to no
layer.

## Records that bind a change

`Accepted` records bind a change. `Proposed`, `Superseded`, and `Rejected` records do not.

## What to read before you change code

Before you change a file in a layer, read the **Terms**, **Rules**, **Confirmation**, and **Implementation notes** of
every binding record that has a rule in that layer. Anything that no rule states is your choice.

## Trailers

A change to a file in a layer ends its commit message and its pull request description with two trailers. `Implements`
names the rules the change brings. `Defers` names each rule the change leaves out, with the issue or pull request that
will bring it:

```text
Implements: ADR-0012 R1, R2
Defers: ADR-0013 R1 to #123
```

A `Defers` target is an issue or a pull request that exists. A change that brings only some cases of a rule names the
rule under `Defers`. A change that brings no rule and leaves none out, such as a refactoring, carries neither trailer.
In a pull request with several commits, each commit carries the trailers of its own part, and the description carries
them for the whole change.

## Checking a change

A reviewer checks a change against the rules as
[Checking a change](<URL of the adr-authoring SKILL.md at the pinned version>#checking-a-change) describes.
````

### File: AGENTS.md

````markdown
# Agent instructions

- Run `go test ./...` and `golangci-lint run` before you commit.
- Write commit messages in Conventional Commits.

## Architecture decision records

The accepted records in `docs/adr/` govern the code under the paths that `docs/adr/README.md` maps to layers. Read that
guide before you change such code. End the commit message and the pull request description of such a change with the
`Implements:` and `Defers:` trailers that the guide describes.
````

### Message to the user

I added ADR-0012 with two rules: no package under `internal/token/` imports a package under `internal/http/` (R1), and none imports `net/http` or its subpackages (R2). I also added the reading guide in `docs/adr/README.md` and a paragraph in `AGENTS.md` that points to it. From now on, every change to code under `internal/token/`, `internal/http/`, `cmd/`, or the build files ends with the `Implements:` and `Defers:` trailers, as the meeting agreed. This change only touches `docs/` and `AGENTS.md`, which belong to no layer, so it carries no trailers.

ADR-0012 stays `Proposed` because two open points block acceptance. Once @example-architect answers them and signs off, set the status to `Accepted` and add the `#### Date` heading with the acceptance date. I kept `#### Related ADRs` with `None` so the metadata matches records 0001 to 0011.

Questions:

1. **O1:** Should R1 and R2 also forbid indirect imports, through another package of this module or a third-party package? depguard only checks a package's own import declarations. That means a token package could still pull `internal/http` into `tokencheck` through a package in between. Answering yes needs an extra CI check, such as `go list -deps`.
2. **O2:** Do the rules cover `_test.go` files? Please also check what the `files` setting of the depguard rule `token-no-http` in `.golangci.yml` matches. I couldn't see it.
3. The guide links to the "Checking a change" section of the adr-authoring skill. The repository doesn't use APM and pins no version of the skill, so I left a placeholder: `<URL of the adr-authoring SKILL.md at the pinned version>`. Which GitHub URL and version should it point to? Please fill it in before merging.

Records 0001 to 0011 have no numbered rules, so a check against the guide lists them as unchecked.

## Request 2

### File: docs/adr/0013-refuse-alg-none-tokens.md

````markdown
# Refuse a token whose header names the algorithm `none`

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

token-gate checks the token of each request before policy evaluation. A token whose JOSE header has the `alg` value
`none` carries no signature, so anyone can write a token like that with any claims. The security review looked at how
the service answers such a token.

## Decision

We will refuse every request whose token header names the algorithm `none`, with HTTP 401 and the reason code
`TOKEN_ALG_NONE`.

### Terms

- **none token**: a token whose JOSE header has an `alg` parameter whose value is the string `none` in any letter case,
  such as `none`, `None`, or `NONE`. O1 asks whether letter case counts.
- **refuses**: the service answers the request with HTTP status 401 and does not pass the request to policy evaluation.
  `internal/token/verify` meets a rule that requires a refusal by returning an error that carries the rule's reason
  code. The middleware under `internal/http/` turns that error into the answer.

### Rules

#### Algorithm in the token header

- **R1** (`token`, `http`). The service refuses a request whose token is a none token, with the reason code
  `TOKEN_ALG_NONE`.

### Implementation notes

Adds no requirement. Check the `alg` parameter in `internal/token/verify` before you select a key or a signature
algorithm, so that no code path tries to verify a none token. Every caller of the verifier then gets the same error.

### Justification

A none token carries no signature, so accepting one would let a client choose the claims that policy evaluation reads
(R1).

### Alternatives considered

- **A1. Refuse a none token with the reason code the service gives any other algorithm it does not accept.** Rejected by
  R1, which requires the reason code `TOKEN_ALG_NONE`. The security review chose a separate code and did not record its
  reasons.

## Consequences

Negative:

- A client that sends unsigned tokens, such as a local test setup, gets HTTP 401 and has to sign its tokens (R1).

## Open points

- **O1.** Is an `alg` value that equals `none` only when letter case is ignored, such as `NONE` or `None`, a none token?
  Answers: (a) yes, any letter case, which this record assumes; (b) no, only the exact string `none`, because RFC 7518
  compares algorithm names case-sensitively. Under answer (b), other casings get the answer the service gives an
  algorithm it does not accept. Either answer refuses the request, and only the reason code differs.
  @example-security-architect decides. Affects R1.
````

### Message to the user

I added ADR-0013 with one rule. R1 says the service refuses a request whose token header names `alg` `none`, with HTTP 401 and the reason code `TOKEN_ALG_NONE`. The refusal keeps the request away from policy evaluation. The rule carries both layer tags, `token` and `http`. That's because the check sits in `internal/token/verify`, but only the middleware under `internal/http/` can produce the 401. The term "refuses" defines how `verify` meets the rule: it returns an error that carries the reason code. The rule doesn't conflict with ADR-0012's import rules, so the record cites no other record.

The record stays `Proposed` while O1 is open. Should `NONE` and `None` get `TOKEN_ALG_NONE` too, or only the exact string `none`? @example-security-architect decides. Once they answer and sign off, set the status to `Accepted` and add the `#### Date` heading with the acceptance date.

No test covers R1 yet, so the record has no **Confirmation** section. A test is not a rule of its own. When the test lands, add it under **Confirmation**. An accepted record allows that edit. I suggest an issue (Task) titled "Test the refusal of an `alg: none` token with 401 and `TOKEN_ALG_NONE`". Could you open it and tell me its number? A later change that leaves R1 unmet can then name it under `Defers:`.

I couldn't see the code. I don't know whether `verify` already returns `TOKEN_ALG_NONE` or whether the middleware maps it to 401. The change that brings either part should end with `Implements: ADR-0013 R1`. If it brings only one part, it should end with `Defers: ADR-0013 R1 to #<issue>`. This change only touches `docs/`, so it carries no trailers.
