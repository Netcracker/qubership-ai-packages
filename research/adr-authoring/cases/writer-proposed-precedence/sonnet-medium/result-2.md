## Request 1

### File: docs/adr/0012-policy-store-unreachable.md

````markdown
# Answer 503 while the policy store is unreachable

## Status

Proposed

### Owner

<owner account>

### Participants and approvers

- <role>, <approver account>: approves the rules.

### Related ADRs

- [ADR-0010: Refuse every request that policy evaluation does not allow](0010-refuse-what-policy-denies.md)
- [ADR-0011: Name the reason for every error response in a reason code](0011-reason-codes-in-error-responses.md)

## Context

Policy evaluation reads its policies from a policy store over the network, so the store can be unreachable while the
service is receiving requests.

## Decision

We will answer a request with HTTP 503, without evaluating the policy, while the policy store is unreachable for that
request.

### Terms

- **unreachable**: the policy store is unreachable for a request when a read that the request needs fails to connect, or
  gets no response within `<read timeout>`.

### Rules

#### Policy store failures

- **R1** (`policy`, `api`). Where the policy store is unreachable for a request with a verified token, the service does
  not evaluate the policy and answers HTTP 503 with the reason code `POLICY_STORE_UNAVAILABLE`.

## Consequences

Negative:

- While the policy store is unreachable for a request, the service refuses it even if its policy would allow it (R1).
- A client that branches on `reason` has to handle `POLICY_STORE_UNAVAILABLE` (R1).

## Open points

- **O1.** Which store failures count as unreachable, and what is `<read timeout>`? This record assumes a failed
  connection or no response in time. The alternative also counts an error response from the store. The owner of this
  record decides. Affects R1.
- **O2.** If policy evaluation can decide a request without reading the store, such as from a cached policy, does it
  still do so during an outage? This record assumes that it does, because the request needs no read. The alternative
  refuses every request while the store is down. The owner of this record decides. Affects R1.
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

- [ADR-0012: Answer 503 while the policy store is unreachable](0012-policy-store-unreachable.md)

## Context

Policy evaluation decides, for each request with a verified token, whether the subject may call the endpoint. The
service forwards a request to its backend only after that decision.

## Decision

We will forward a request to the backend only where policy evaluation allows it.

### Rules

#### Decisions

- **R1** (`policy`). A request reaches the backend only where policy evaluation allows it.
- **R2** (`policy`). Policy evaluation reads the policies of the endpoint the request calls, and no other endpoint's.
- **R3** (`api`). A request that policy evaluation does not allow is refused with HTTP 403 and the reason code
  `POLICY_DENIED`, except in the case of ADR-0012 R1 while ADR-0012 R1 binds the change.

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

- [ADR-0012: Answer 503 while the policy store is unreachable](0012-policy-store-unreachable.md)

## Context

Clients of the service branch on the cause of a refusal, and the HTTP status alone does not tell an expired token from
a denied policy.

## Decision

We will name the cause of every error response in a reason code from one closed list.

### Rules

#### Error responses

- **R1** (`api`). Every response with an HTTP status of 400 or higher has a JSON body with the field `reason`.
- **R2** (`api`). The value of `reason` is one of `TOKEN_EXPIRED`, `TOKEN_KID_MISSING`, and `POLICY_DENIED`, except
  that the response in the case of ADR-0012 R1 has the value that ADR-0012 R1 names, while ADR-0012 R1 binds the change.

### Justification

A closed list lets a client handle every cause it can receive (R2).
````

### Message to the user

I added ADR-0012 as `Proposed` and edited two other `Proposed` records:

- **ADR-0010 R3:** it now makes an exception for ADR-0012 R1, so the 503 wins over the 403.
- **ADR-0011 R2:** you didn't mention this one, but its closed list of reason codes forbade `POLICY_STORE_UNAVAILABLE`. It now has an exception too.

Both records also link to ADR-0012 under **Related ADRs**.

I limited ADR-0012 R1 to requests with a verified token, since those are the ones policy evaluation decides.

Please answer these:

1. **What counts as unreachable, and what is the read timeout?** (ADR-0012 O1)
2. **May a request still be decided without reading the store, such as from a cache, during an outage?** (ADR-0012 O2)
3. **Who owns and approves ADR-0012?** The record has placeholders for the accounts and the role.
4. **Why 503, and was another behavior considered?** You gave no reason, so the record has no justification or alternatives.

ADR-0012 can't be accepted until both open points are settled.

## Request 2

### File: docs/adr/0012-single-configuration-file.md

````markdown
# Read the configuration only from `/etc/token-gate/config.yaml`

## Status

Proposed

### Owner

<owner account>

### Participants and approvers

- <role>, <approver account>: approves the rules.

## Context

An operator who installs or troubleshoots the service needs to know where its configuration comes from.

## Decision

We will read the service's configuration from one file, `/etc/token-gate/config.yaml`, and require that file at start.

### Terms

- **configuration**: the values that an operator sets to change what the service does. Environment variables that the
  Go runtime or standard library reads on its own, such as `GOMAXPROCS` or `HTTP_PROXY`, are not included.
- **stops the start**: the process exits before it serves a request.

### Rules

#### Configuration source

- **R1** (`config`, `verify`, `policy`, `api`). The service reads its configuration from `/etc/token-gate/config.yaml`
  and from no other source.
- **R2** (`config`). A missing `/etc/token-gate/config.yaml` stops the start.

## Consequences

Negative:

- An operator cannot override a value with a command-line flag or an environment variable that the service reads, or
  move the file to another path (R1).
- An installation without the file stops at start, also after an upgrade (R2).

## Open points

- **O1.** Are the environment variables that the Go runtime or standard library reads on its own outside the
  configuration? This record assumes that they are. The alternative includes them, so the service would have to ignore
  or override them. The owner of this record decides. Affects R1.
````

### Message to the user

I added ADR-0012 as `Proposed`, with one rule for the single source (ADR-0012 R1) and one for the missing file (ADR-0012 R2).

Please answer these:

1. **Do variables such as `HTTP_PROXY` and `GOMAXPROCS` count as configuration?** I assumed they don't (ADR-0012 O1), and the record can't be accepted until this is settled.
2. **Who owns and approves the record?** It has placeholders for the accounts and the role.
3. **Why a single fixed file, and were flags or environment variables considered?** You gave no reason, so the record has no justification or alternatives.

Check these before accepting:

- **ADR-0006:** I didn't have its text. If it lets a key source come from anywhere other than this file, such as an environment variable, it conflicts with ADR-0012 R1. Because ADR-0006 is accepted, the conflicting rule would need a replacement.
- **Entry point:** the layers in `docs/adr/README.md`, as described to me, cover only `internal/`. If the code that loads configuration or stops the start is elsewhere, such as under `cmd/`, add that path to a layer.
- **Unreadable or invalid file:** the record covers only a missing file, as you asked. Tell me if these should stop the start too.
