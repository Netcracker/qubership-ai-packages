## Request 1

### File: docs/adr/0012-answer-503-when-policy-store-unreachable.md

````markdown
# Answer HTTP 503 when the policy store is unreachable

## Status

Proposed

### Owner

<owner>

### Participants and approvers

- <role>, <account>: approves the rules.

### Related ADRs

- [ADR-0010: Refuse every request that policy evaluation does not allow](0010-refuse-what-policy-denies.md)
- [ADR-0011: Name the reason for every error response in a reason code](0011-reason-codes-in-error-responses.md)

## Context

Policy evaluation reads its policies from a policy store over the network, so the store can be unreachable while the
service is receiving requests.

## Decision

We will answer a request with HTTP 503 and a reason code of its own, without evaluating the policy, when the policy store
is unreachable.

### Terms

- **unreachable**: the policy store is unreachable for a request when a read from the store that the request needs gets
  no response, because the connection fails or the read times out.

### Rules

#### Unreachable policy store

- **R1** (`policy`, `api`). A request with a verified token, for which the policy store is unreachable, is answered with
  HTTP 503 and the reason code `POLICY_STORE_UNAVAILABLE`, and no policy is evaluated for it.

### Alternatives considered

- **A1. Refuse the request with HTTP 403 and `POLICY_DENIED`.** This is the answer of ADR-0010 R3 to a request that
  policy evaluation does not allow. This record reverses it for an unreachable policy store (R1).

## Consequences

Negative:

- A client that branches on the reason code has one more value to handle (R1).

## Open points

- **O1.** Does an error response from the policy store also count as unreachable? This record assumes that it does not.
  The other answer is that a read that gets an error response counts too. The owner of this record decides. It affects
  R1.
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

- [ADR-0012: Answer HTTP 503 when the policy store is unreachable](0012-answer-503-when-policy-store-unreachable.md)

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
  `POLICY_DENIED`, except a request that ADR-0012 R1 covers. This exception applies only while ADR-0012 R1 binds the
  change.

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

- [ADR-0012: Answer HTTP 503 when the policy store is unreachable](0012-answer-503-when-policy-store-unreachable.md)

## Context

Clients of the service branch on the cause of a refusal, and the HTTP status alone does not tell an expired token from
a denied policy.

## Decision

We will name the cause of every error response in a reason code from one closed list.

### Rules

#### Error responses

- **R1** (`api`). Every response with an HTTP status of 400 or higher has a JSON body with the field `reason`.
- **R2** (`api`). The value of `reason` is one of `TOKEN_EXPIRED`, `TOKEN_KID_MISSING`, and `POLICY_DENIED`, except in a
  response that ADR-0012 R1 covers, which carries the reason code that ADR-0012 R1 names. This exception applies only
  while ADR-0012 R1 binds the change.

### Justification

A closed list lets a client handle every cause it can receive (R2).
````

### Message to the user

I added ADR-0012 as `Proposed` and edited two other `Proposed` records, which I took to be on the same branch:

- **ADR-0010 R3:** it now makes an exception for ADR-0012 R1, so the 503 wins over the 403.
- **ADR-0011 R2:** its closed list did not allow `POLICY_STORE_UNAVAILABLE`, so it now makes the same kind of exception. @api-owner should see this change.

Questions for you:

1. Who owns ADR-0012, and who approves it (role and GitHub account)? Both are placeholders.
2. Does an error response from the policy store count as unreachable (ADR-0012, O1)? I assumed only a failed connection or a timeout does. Under that assumption, ADR-0012 R1 does not cover an error response. O1 blocks `Accepted`.
3. Why 503 rather than 403? You didn't give a reason, so the record states none. If you send one, I'll add it as the justification.

## Request 2

### File: docs/adr/0012-read-configuration-only-from-one-file.md

````markdown
# Read the configuration only from `/etc/token-gate/config.yaml`

## Status

Proposed

### Owner

<owner>

### Participants and approvers

- <role>, <account>: approves the rules.

## Context

token-gate is a Go service whose behavior an operator can set through configuration.

## Decision

We will read the service's configuration only from `/etc/token-gate/config.yaml`, and stop the start when that file is
missing.

### Terms

- **configuration**: the values that an operator sets to change what the service does. The policies in the policy store
  are not part of it.
- **stops the start**: the process exits before it serves a request. Code below the program's entry point meets this by
  returning an error that makes the process exit.

### Rules

#### Configuration file

- **R1** (`verify`, `policy`, `api`, `config`). The service reads its configuration from
  `/etc/token-gate/config.yaml` and from no other source.
- **R2** (`config`). A missing `/etc/token-gate/config.yaml` stops the start.

## Consequences

Negative:

- An installation that sets values through another source, such as an environment variable or a command-line flag, has
  to move them into the file (R1).
- An installation without the file stops the start, even if the default values would have been enough for it (R2).

## Open points

- **O1.** Do environment variables that the Go runtime or a library reads by itself, such as `GOMAXPROCS` or
  `HTTPS_PROXY`, count as configuration? This record assumes that they do, so R1 forbids the service to take a value from
  them. The other answer is that R1 covers only the values that the service's own code reads. The owner of this record
  decides. It affects R1.
````

### Message to the user

I added ADR-0012 as `Proposed`.

Questions for you:

1. Who owns this record, and who approves it (role and GitHub account)? Both are placeholders.
2. Should `HTTPS_PROXY`, `GOMAXPROCS`, and similar variables be ignored too (O1)? I assumed "only from the file" covers them. Meeting that may take extra code, because Go and its libraries read some of these by default. O1 blocks `Accepted`.
3. Should a file that exists but can't be read or parsed also stop the start? I recommend that it does, so the service never runs on settings the operator didn't intend. ADR-0012 R2 covers only a missing file, as you described it. If you agree, I'll extend that rule.
4. Why a single fixed file? You didn't give a reason, so the record has no justification section.

I didn't have the text of ADR-0006. If it lets a key source be set anywhere other than this file, such as in an environment variable, it conflicts with ADR-0012 R1. Please check that, or send me the record.
