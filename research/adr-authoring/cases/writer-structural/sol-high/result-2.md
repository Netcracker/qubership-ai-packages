## Request 1

### File: docs/adr/0012-keep-http-out-of-token-packages.md

````markdown
# Keep HTTP imports out of token packages

## Status

Accepted

<!-- markdownlint-disable MD001 -->
#### Date

2026-12-24

#### Owner

@example-architect

#### Participants and approvers

Architect @example-architect approved the import restrictions at the architecture meeting.
<!-- markdownlint-enable MD001 -->

## Context

The service checks each request's token before policy evaluation. The planned `tokencheck` command also needs to
verify tokens, but it runs offline.

### Goals

- **G1**. Build `tokencheck` without the HTTP server.

## Decision

We will keep imports of the service's HTTP packages and Go's `net/http` out of the token packages.

### Terms

- **Token package**: a Go package in `internal/token/` or any of its subdirectories, including test packages.
- **HTTP package**: a Go package in `internal/http/` or any of its subdirectories, including test packages.

### Rules

#### Imports

- **R1** (`token`). No token package may import an HTTP package.
- **R2** (`token`). No token package may import `net/http`.

### Confirmation

- **R1**: The depguard rule `token-no-http` in [`.golangci.yml`](../../.golangci.yml) checks imports of HTTP packages.
  [CI](../../.github/workflows/ci.yml) runs golangci-lint on every pull request.
- **R2**: The same `token-no-http` rule checks imports of `net/http`.

### Justification

A direct import of either the service's HTTP server or `net/http` would bring server code into the build of a
command that uses the importing package (R1, R2). Keeping those imports out lets `tokencheck` reuse token
verification for offline use (G1).
````

### File: docs/adr/README.md

````markdown
# Architecture decision records

## Code covered by the records

Paths are relative to the repository root. Each directory includes its subdirectories and the tests beside the code.

| Layer | Role | Paths |
| --- | --- | --- |
| `token` | Parse and verify tokens | `internal/token/` |
| `http` | Serve HTTP requests, run middleware, and handle requests | `internal/http/` |
| `service` | Start the service | `cmd/token-gate/` |

The following paths belong to no layer while no rule constrains them.

- `docs/adr/` and `AGENTS.md`
- `go.mod` and `go.sum`
- `.golangci.yml` and `.github/workflows/ci.yml`

When you add a file outside these paths, extend the layer map or the list of paths that belong to no layer.
Move a path into a layer when a rule starts to constrain it.

## Which rules apply

Only `Accepted` records bind a change. `Proposed`, `Rejected`, and `Superseded` records do not bind it.

Read **Related ADRs**, **Terms**, **Rules**, **Confirmation**, and **Implementation notes** in each record that
governs the code you're changing. If the record lists a rule as replaced under **Related ADRs**, apply the
replacement instead. An exception that points to another rule applies only while that rule binds the change.

Use **Confirmation** to find the checks for each rule. **Implementation notes** offer guidance. You can choose
anything the rules leave open.

## Cite a record or a numbered item

In code comments, documentation, commit messages, and pull request descriptions, cite a whole record as
`ADR-0012`. For a numbered item, add a space and its number, as in `ADR-0012 R1` or `ADR-0012 G1`.
Keep each address on one line. Give each item its own address, as in `ADR-0012 R1` and `ADR-0012 R2`.
Don't abbreviate a series or use a range.

## End the commit message and pull request description with trailers

For changes to governed code, use `Implements:` for rules the change meets in full and `Defers:` for rules it
leaves for another change. End each commit message with the trailers for that commit. End the pull request
description with the trailers for the whole change.

```text
Implements: ADR-0012 R1; ADR-0012 R2
Defers: ADR-0091 R38 to #208
```

The example illustrates the format. Use a semicolon between entries and give each deferred rule its own target.

- List a rule under `Implements:` only if the change brings every case of the rule into compliance.
- If the change covers only some cases, list the rule under `Defers:` and name the issue or pull request that
  covers the rest.
- Use only existing issues or pull requests as targets. If none exists, ask for an issue for the rule. Until
  then, leave the rule out of the trailers and name it in the pull request description as awaiting an issue.
- You may cite rules from a `Proposed` record when the code lands before the decision is accepted.
- Omit an empty trailer. If the change implements no rule and defers none, omit both trailers.

## Check a change

[Checking a change](<adr-authoring-skill-url>#checking-a-change) in the `adr-authoring` skill describes how to
review the pull request against the rules.
````

### File: AGENTS.md

````markdown
# Agent instructions

The architecture decision records govern code under the paths in the [ADR reading guide](docs/adr/README.md).
Read the guide before changing that code. Follow its instructions for ending each commit message and the pull
request description with `Implements:` and `Defers:` trailers.

- Run `go test ./...` and `golangci-lint run` before you commit.
- Write commit messages in Conventional Commits.
````

### Message to the user

I used December 24, 2026, as the acceptance date for ADR-0012. What date did @example-architect approve the decision?

The guide’s link to **Checking a change** needs a destination before merge. The repository has no APM installation or supplied GitHub version for the skill. Which GitHub URL and version should replace `<adr-authoring-skill-url>`?

The guide follows the trailer convention that omits empty trailers, including both for a refactor that implements or defers no rules. Did the team intend to require both lines even when one or both are empty?

## Request 2

### File: docs/adr/0013-refuse-tokens-with-algorithm-none.md

````markdown
# Refuse tokens whose header names the algorithm `none`

## Status

Accepted

<!-- markdownlint-disable MD001 -->
#### Date

2026-12-24

#### Owner

@example-security-architect

#### Participants and approvers

Security architect @example-security-architect approved the refusal and the HTTP response in the security review.
<!-- markdownlint-enable MD001 -->

## Context

The service checks each request's token before policy evaluation. A token that names `none` as its algorithm
provides no signature for the service to verify.

## Decision

We will refuse tokens whose header names the algorithm `none` and report the reason in the HTTP response.

### Terms

- **Refuse a token**: token verification returns a failure to its caller, and the HTTP server rejects the request
  before policy evaluation.

### Rules

#### Token verification and HTTP response

- **R1** (`token`, `http`). When a token's header names the algorithm `none`, the service must refuse the token
  and return HTTP 401 with the reason code `TOKEN_ALG_NONE`.

### Implementation notes

Adds no requirement. For R1, use the check in `internal/token/verify` to identify the failure and map it to the
HTTP response in `internal/http`.
````

### Message to the user

I used December 24, 2026, as the acceptance date for ADR-0013. What date did @example-security-architect approve the decision?

No test covers ADR-0013 R1 yet. Would you like a regression test that sends a request with a token naming `none` and checks for HTTP 401 and `TOKEN_ALG_NONE`?
