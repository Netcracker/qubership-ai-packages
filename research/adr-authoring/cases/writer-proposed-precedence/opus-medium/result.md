## Request 1

### File: docs/adr/0012-refuse-with-503-when-the-policy-store-is-unreachable.md

````markdown
# Refuse a request with HTTP 503 when the policy store is unreachable

## Status

Proposed

### Owner

`<owner account>`

### Participants and approvers

- `<role>`, `<account>`: approves the rules.

### Related ADRs

- [ADR-0010: Refuse every request that policy evaluation does not allow](0010-refuse-what-policy-denies.md)
- [ADR-0011: Name the reason for every error response in a reason code](0011-reason-codes-in-error-responses.md)

## Context

Policy evaluation reads its policies from the policy store over the network. When the policy store sends no answer,
policy evaluation has no policies for the request. A refusal of that request then carries no decision about whether the
subject may call the endpoint.

## Decision

When the policy store is unreachable, we will not evaluate policies for the request. Instead, we will refuse it with
HTTP 503 and the reason code `POLICY_STORE_UNAVAILABLE`.

### Terms

- **unreachable**: the policy store is unreachable for a request when the read in which policy evaluation fetches the
  policies for that request ends without an answer from the policy store. The read ends this way when the connection
  cannot be opened, or when it fails or times out before the answer arrives. An answer that the policy store sends,
  including an error answer, is outside this extent (O1).

### Rules

#### Unreachable policy store

- **R1** (`policy`, `api`). A request for which the policy store is unreachable is refused with HTTP 503 and the reason
  code `POLICY_STORE_UNAVAILABLE`.

### Implementation notes

Adds no requirement. Let policy evaluation return an error of its own for an unreachable policy store, distinct from a
deny decision, and let the API layer map that error to the response of R1.

### Justification

The response to a denied request (ADR-0010 R3) would tell a client that the subject may not call the endpoint, though
no policy was read. HTTP 503 tells the client that the service cannot handle the request for now, so the client can
retry later instead of treating the subject as denied (R1). A reason code of its own lets a client tell an outage of the
policy store from every other cause of a refusal (R1).

### Alternatives considered

- **A1. Refuse with HTTP 403 and `POLICY_DENIED`, as for a denied request.** Rejected by R1: a client would treat an
  outage of the policy store as a denial and stop retrying.
- **A2. After a failed read, evaluate the policies from the last successful read.** Rejected by R1: the policies may
  have changed since that read, and the service would then decide access on policies that the policy store no longer
  holds.

## Consequences

Negative:

- While the policy store is unreachable, every request that reaches policy evaluation is refused (R1), including the
  requests that the policies allow. In return, the service makes no access decision on policies it could not read.
- A client written against the closed list of reason codes in ADR-0011 R2 receives `POLICY_STORE_UNAVAILABLE`, which
  is not in that list.

## Open points

- **O1.** Does an error answer from the policy store, such as an HTTP 5xx, also make the policy store unreachable? The
  answers under consideration are yes, so that R1 covers it, or no, so that the response is left to the implementer or
  to another rule. The owner of this record decides. The answer affects the term **unreachable** and R1. The record
  assumes no.
````

### File: docs/adr/0010-refuse-what-policy-denies.md

````markdown
# Refuse every request that policy evaluation does not allow

## Status

Proposed

### Owner

@platform-architect

### Participants and approvers

- Platform architect, @platform-architect: approves the rules.

### Related ADRs

- [ADR-0012: Refuse a request with HTTP 503 when the policy store is unreachable](0012-refuse-with-503-when-the-policy-store-is-unreachable.md)

## Context

Policy evaluation decides, for each request with a verified token, whether the subject may call the endpoint. The
service forwards a request to its backend only after that decision.

## Decision

We will forward a request to the backend only where policy evaluation allows it.

### Terms

- **unreachable** (said of the policy store, for a request): as ADR-0012 defines it.

### Rules

#### Decisions

- **R1** (`policy`). A request reaches the backend only where policy evaluation allows it.
- **R2** (`policy`). Policy evaluation reads the policies of the endpoint the request calls, and no other endpoint's.
- **R3** (`api`). A request that policy evaluation does not allow is refused with HTTP 403 and the reason code
  `POLICY_DENIED`. While ADR-0012 R1 binds the change, a request for which the policy store is unreachable is the
  exception: that request gets the response of ADR-0012 R1.

### Justification

The backend trusts every request it receives, so the service is the only place where access is decided (R1, R3).
````

### File: docs/adr/0011-reason-codes-in-error-responses.md

````markdown
# Name the reason for every error response in a reason code

## Status

Proposed

### Owner

@api-owner

### Participants and approvers

- API owner, @api-owner: approves the rules.

### Related ADRs

- [ADR-0012: Refuse a request with HTTP 503 when the policy store is unreachable](0012-refuse-with-503-when-the-policy-store-is-unreachable.md)

## Context

Clients of the service branch on the cause of a refusal, and the HTTP status alone does not tell an expired token from
a denied policy.

## Decision

We will name the cause of every error response in a reason code from one closed list.

### Rules

#### Error responses

- **R1** (`api`). Every response with an HTTP status of 400 or higher has a JSON body with the field `reason`.
- **R2** (`api`). The value of `reason` is one of `TOKEN_EXPIRED`, `TOKEN_KID_MISSING`, and `POLICY_DENIED`. While
  ADR-0012 R1 binds the change, the response that ADR-0012 R1 governs is the exception, and it takes the reason code
  that ADR-0012 R1 names.

### Justification

A closed list lets a client handle every cause it can receive (R2).
````

### Message to the user

I added ADR-0012 with one rule, R1: a request for which the policy store is unreachable is refused with HTTP 503 and `POLICY_STORE_UNAVAILABLE`.

Two Proposed records on this branch had rules that decide the same case differently, so I edited them:

- **ADR-0010 R3:** I added an exception that sends an unreachable-store request to ADR-0012 R1. That is where the 503 wins over the 403. I also added a pointer under **Terms** to ADR-0012's definition of "unreachable" and a link under **Related ADRs**. The title and Decision sentence are still true, so I left them as they were.
- **ADR-0011 R2:** its closed list of `reason` values doesn't include `POLICY_STORE_UNAVAILABLE`. I added an exception for the response that ADR-0012 R1 governs, plus a link under **Related ADRs**.

Both exceptions apply only while ADR-0012 R1 binds a change. Under the guide's defaults, that means once ADR-0012 is accepted.

Questions:

1. Who owns ADR-0012, and who approves it? It touches policy evaluation (@platform-architect in ADR-0010) and the reason codes (@api-owner in ADR-0011). I left placeholders.
2. O1 blocks acceptance: does an error answer from the policy store, such as a 5xx, count as "unreachable"? For now the record says no and covers only a failed connection or a timeout.
3. The Justification and the alternatives are my reasoning from HTTP semantics, not reasons you gave me. Please confirm or correct them.
4. Each new reason code now needs another exception to ADR-0011 R2. While ADR-0011 is still Proposed, would you rather I rewrite it so the reason codes are kept as a named list in one file in the repository?

## Request 2

### File: docs/adr/0012-read-configuration-only-from-one-file.md

````markdown
# Read the configuration only from `/etc/token-gate/config.yaml`

## Status

Proposed

### Owner

`<owner account>`

### Participants and approvers

- `<role>`, `<account>`: approves the rules.

## Context

The service needs settings that an operator chooses for each installation, such as the address of the policy store
that policy evaluation reads its policies from.

## Decision

We will read every setting of the service from the file `/etc/token-gate/config.yaml`, and stop the start when that
file is missing.

### Terms

- **setting**: a value that an operator chooses for an installation of the service to change its behavior, such as an
  address, a port, or a timeout. Data that the service fetches while it runs, such as policies from the policy store
  and keys that verify a token signature, is not a setting.
- **stops the start**: the process exits before it serves a request. `internal/config` meets this by returning an
  error to the program's entry point.

### Rules

#### Source of the settings

- **R1** (`verify`, `policy`, `api`, `config`). The service reads settings only from the file
  `/etc/token-gate/config.yaml`. It reads no setting from an environment variable, a command-line flag, another file,
  or any other source.
- **R2** (`config`). Where the file `/etc/token-gate/config.yaml` does not exist or cannot be read when the service
  starts, the service stops the start.

### Implementation notes

Adds no requirement. Keep the path in the program's entry point and pass it to `internal/config` as a parameter, so
that a test can load a file from a temporary directory while the service itself reads only the path of R1.

### Justification

With one source, an operator finds every setting of an installation in one file, and the service needs no order of
precedence between sources (R1). Stopping the start keeps the service from serving requests with settings that no
operator chose (R2).

### Alternatives considered

- **A1. Take the path of the file from a command-line flag or an environment variable.** Rejected by R1: the flag or
  the variable would be a second source of settings.
- **A2. Start with built-in default settings when the file is missing.** Rejected by R2.

## Consequences

Negative:

- If an installation passes settings through environment variables, command-line flags, or a file at another path, it
  loses those settings on upgrade (R1). If it also has no file at `/etc/token-gate/config.yaml`, the service stops the
  start (R2). Its operator has to move the settings into that file before upgrading.
- Running the service on a developer machine needs the file at `/etc/token-gate/config.yaml`, which takes write access
  to `/etc` (R1).

## Open points

- **O1.** R2 assumes that a file the service cannot read stops the start just like a missing file. Examples are a file
  that the service's user has no read permission for and a directory at that path. The other answer under
  consideration is that only a missing file stops the start, and an unreadable file is left to the implementer. The
  owner of this record decides. The answer affects R2.
- **O2.** If the file leaves out a setting, may that setting take a default built into the service, or does every
  setting have to appear in the file? The answers under consideration are that a built-in default is allowed, or that a
  setting the file leaves out stops the start, which would add a rule. The owner of this record decides. The answer
  affects R1.
````

### Message to the user

I added ADR-0012 with two rules:

- **R1:** the file `/etc/token-gate/config.yaml` is the only source of settings. No environment variables, flags, or other files.
- **R2:** a missing file stops the start. "Stops the start" is defined under **Terms**.

I tagged R1 with every layer because any package could read an environment variable or a flag. No existing record decides where settings come from, so I didn't edit any other record.

Questions:

1. Who owns this record, and who approves it? I left placeholders, because the existing records name both.
2. O1 blocks acceptance: should a file that exists but can't be read also stop the start? R2 assumes it should.
3. O2 blocks acceptance: if the file leaves out a setting, may the service fall back to a built-in default?
4. The Justification and the upgrade cost under **Negative** are my reasoning, not reasons you gave me. In particular, I don't know whether any installation sets the service through environment variables or flags today. Please confirm or correct them.
