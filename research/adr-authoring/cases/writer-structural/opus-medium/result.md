## Request 1

### File: docs/adr/0012-token-packages-without-http.md

````markdown
# Keep the packages under `internal/token/` free of `internal/http/` and `net/http` imports

## Status

Accepted

<!-- markdownlint-disable MD001 -->
#### Date

2026-12-24

#### Owner

@example-architect

#### Participants and approvers

Architect, @example-architect: approves the decision

#### Related ADRs

None
<!-- markdownlint-enable MD001 -->

## Context

The packages under `internal/token/` parse and verify tokens, and `internal/http/` holds the HTTP server, its
middleware, and its handlers. A command-line tool, `tokencheck`, is planned. It will verify tokens offline with the
token packages, and it has to build without the HTTP server.

## Decision

We will keep every package under `internal/token/` free of imports of `net/http` and of the packages under
`internal/http/`.

### Terms

- **token package**: a Go package whose directory is under `internal/token/`.
- **imports**: a package imports another when one of its Go files, `_test.go` files included, names the other package in
  an `import` declaration. A package that is reached only through a third package is not imported in this sense.

### Rules

#### Imports of the token packages

- **R1** (`token`). No token package imports a package under `internal/http/`.
- **R2** (`token`). No token package imports `net/http`.

### Confirmation

- **R1**: the depguard rule `token-no-http` in `.golangci.yml`, which golangci-lint runs in `.github/workflows/ci.yml`
  on every pull request.
- **R2**: the same depguard rule.

### Implementation notes

Adds no requirement. Return errors and result types that carry no HTTP types from the token packages, and map them to
HTTP statuses in `internal/http/`.

## Consequences

Negative:

- R1 and R2 cover direct imports only. A token package that imports a third package which imports `net/http` meets both
  rules, and `tokencheck` would then still build with `net/http`.
````

### File: docs/adr/README.md

````markdown
# Reading guide for the decision records

The records in this directory govern the code under the paths in **Layers**. Read the records that govern the code
before you change it.

## Layers

The tag after a rule number, such as `token` in "**R1** (`token`)", names the layer that the rule constrains. A test
beside its code belongs to the layer of that code.

| Layer | Role | Paths |
| --- | --- | --- |
| `token` | Parses and verifies tokens | `internal/token/` |
| `http` | HTTP server, middleware, and handlers | `internal/http/` |
| `cmd` | Entry points of the programs | `cmd/` |

These paths belong to no layer: `docs/adr/`, `AGENTS.md`, `.github/`, `.golangci.yml`, `go.mod`, and `go.sum`. When a
new rule constrains one of them, move it to a layer in the same change. A change that adds a file outside every path
listed here extends the table or this list.

## Which records bind

Only `Accepted` records bind a change. `Proposed`, `Rejected`, and `Superseded` records do not.

A rule does not apply when its own record names it as replaced under **Related ADRs**. The replacing rule governs
instead.

## What to read in a record

Read **Related ADRs**, **Terms**, **Rules**, **Confirmation**, and **Implementation notes**. Anything that no rule
states is your choice.

The records ADR-0001 to ADR-0011 have no numbered rules. Read their **Decision** section instead. The trailers cannot
name them.

## How to cite a rule

Use this form in code comments, documentation, commit messages, and pull request descriptions:

- Write the record and the number: `ADR-0012 R1`. The same form holds for any other numbered element, such as a premise,
  a goal, an alternative, or an open point.
- Give each rule its own address: `ADR-0012 R1 and ADR-0012 R2`. Do not write a range, and do not name the record once
  for several numbers.
- Keep an address on one line, with one space between the record and the number. Where the citation is a link, its text
  is the whole address.
- Use the number alone, `R1`, only inside the record that defines it, and not under its **Related ADRs**.

## Trailers

A change to code under the paths of a layer declares the rules it brings and the rules it leaves for later. Put the
trailers at the end of the commit message and of the pull request description. The numbers in this example are
illustrative:

```text
Implements: ADR-0012 R1; ADR-0013 R4
Defers: ADR-0012 R2 to #208
```

- `Implements` names each rule that the change brings, and claims every case of that rule.
- `Defers` names each rule that the change leaves out, with the change that will bring it. A rule of which the change
  brings only some cases goes under `Defers`, with the change that brings the rest.
- A `Defers` target is an issue or a pull request that exists. Where none exists, ask the user to open an issue for the
  rule. Never write a guessed number or a placeholder. Until the issue exists, leave the rule out of the trailers, and
  say in the description which rules wait for a change that has no issue yet.
- In a pull request with several commits, each commit carries the trailers of its own part, and the description carries
  the trailers of the whole change. A checker reads the description.
- The trailers may name a rule of a `Proposed` record.
- A change that brings no rule and leaves none out, such as a refactoring or a fix that keeps every rule met, carries
  neither trailer.

## Checking a change

To check a change against the rules, follow **Checking a change** in the `adr-authoring` skill.
````

### File: AGENTS.md

````markdown
# Agent instructions

- Run `go test ./...` and `golangci-lint run` before you commit.
- Write commit messages in Conventional Commits.

The records in `docs/adr/` govern the code under the paths that [the reading guide](docs/adr/README.md) maps. Read the
guide before you change that code. End the commit message and the pull request description of the change with the
`Implements:` and `Defers:` trailers, as the guide describes.
````

### Message to the user

I recorded the import decision as ADR-0012, added the reading guide in `docs/adr/README.md`, and pointed `AGENTS.md` at the guide.

- **Status:** ADR-0012 is `Accepted`, because you said @example-architect approves it. I dated it today, 2026-12-24.
- **Trailers:** the guide asks for them on changes to code under `internal/token/`, `internal/http/`, and `cmd/`. A change that neither brings a rule nor leaves one out, such as a refactoring, carries no trailers.
- **Older records:** ADR-0001 to ADR-0011 stay as they are. They have no numbered rules, so trailers cannot name them, and the guide sends readers to their Decision section.

Please answer these before you merge, because the rules of an accepted record are final after that:

1. Was the decision accepted on a different date, such as the day of the meeting?
2. Are direct imports all you want to forbid? A token package could still reach `net/http` through another package, and depguard would not report it. ADR-0012 lists this gap under Negative. If `tokencheck` must be protected from it, the record needs a rule on transitive dependencies and a check such as one built on `go list -deps`.
3. Should the rules cover test files and the subpackages of `net/http`? I included `_test.go` files. ADR-0012 R2 names only `net/http` itself, not subpackages such as `net/http/httptest`. I have not seen `.golangci.yml`, so please confirm that `token-no-http` covers test files.
4. Which URL and version of the `adr-authoring` skill should the guide link to? The guide names its "Checking a change" section without a link, because I don't have the address.

## Request 2

### File: docs/adr/0013-refuse-tokens-with-algorithm-none.md

````markdown
# Refuse a token whose header names the algorithm `none`

## Status

Accepted

<!-- markdownlint-disable MD001 -->
#### Date

2026-12-24

#### Owner

@example-security-architect

#### Participants and approvers

Security architect, @example-security-architect: approves the decision

#### Related ADRs

None
<!-- markdownlint-enable MD001 -->

## Context

The service checks the token of each request before policy evaluation. JSON Web Signature defines `none` as the algorithm
of a token without a signature ([RFC 7518, section 3.6](https://www.rfc-editor.org/rfc/rfc7518#section-3.6)). Anyone can
write such a token, so its content does not show who issued it.

## Decision

We will refuse every token whose header names the algorithm `none`, and give the refusal a reason code of its own.

### Rules

#### Refusal of unsigned tokens

- **R1** (`token`, `http`). When the header of a request's token names the algorithm `none`, `internal/token/verify`
  refuses the token with the reason code `TOKEN_ALG_NONE`, and the HTTP server refuses the request with HTTP 401 and
  that reason code.

### Implementation notes

Adds no requirement. Return the refusal from `internal/token/verify` as an error that carries the reason code, and map
that error to HTTP 401 in `internal/http/`.
````

### Message to the user

I recorded the decision as ADR-0013, with one rule, ADR-0013 R1. The reading guide and `AGENTS.md` need no change.

- **Status:** ADR-0013 is `Accepted`, because you said @example-security-architect approves it. I dated it today, 2026-12-24.
- **Where the work happens:** the check and the reason code sit in `internal/token/verify`. The HTTP 401 comes from `internal/http/`, because ADR-0012 R2 keeps `net/http` out of the token packages.
- **Missing test:** the record has no Confirmation section, because no test covers the rule yet. Add the section when the test lands. An accepted record may take that edit. The test should cover both the refusal in `internal/token/verify` and the HTTP 401 response.
- **Trailer:** the code change that brings the whole rule ends with `Implements: ADR-0013 R1`.

Please answer these before you merge, because the rule is final after that:

1. Was the decision accepted on a different date, such as the day of the security review?
2. Should other spellings, such as `None` or `NONE`, get the same refusal? The rule names only `none`, as you gave it. Attackers use other spellings to get past an exact comparison, so @example-security-architect should decide this.
3. Where does the client find the reason code: in a field of the response body, or in a header? You didn't say, so the rule leaves it open.
4. Are the tokens in JSON Web Signature format? I assumed so in the Context, which explains the refusal by the meaning of `none` in RFC 7518.
