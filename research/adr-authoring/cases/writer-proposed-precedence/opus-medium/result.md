## Request 1

### File: docs/adr/0012-answer-503-when-the-policy-store-is-unreachable.md

````markdown
# Answer HTTP 503 when the policy store is unreachable

## Status

Proposed

### Owner

<owner account>

### Participants and approvers

- <role>, <account>: approves the rules.

### Related ADRs

- [ADR-0010: Refuse every request that policy evaluation does not allow](0010-refuse-what-policy-denies.md)

## Context

Policy evaluation reads its policies from a policy store over the network. While the store is unreachable, the service
cannot tell whether the subject may call the endpoint.

## Decision

We will refuse a request with HTTP 503 and a reason code of its own when the policy store is unreachable, instead of
evaluating the policy.

### Terms

- **unreachable**: the policy store is unreachable for a request when the service ends its attempts to read the policies
  for that request without a complete response from the store. Examples are a refused connection, a connection that
  breaks, and a read that reaches its time limit. A store that responds with an error is not unreachable.

### Rules

#### Policy store failures

- **R1** (`policy`, `api`). A request for which the policy store is unreachable is refused with HTTP 503 and the reason
  code `POLICY_STORE_UNAVAILABLE`, and no policy is evaluated for that request.

## Consequences

Negative:

- While the policy store is unreachable, the service also refuses requests that the policies would allow (R1). In return,
  no request reaches the backend without an access decision.

## Open points

- **O1.** Does a policy store that responds with an error, such as an internal server error, count as unreachable? The
  record assumes that it does not. The alternative is to refuse such a request as R1 says. The owner of this record
  decides. The answer affects R1.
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

- [ADR-0012: Answer HTTP 503 when the policy store is unreachable](0012-answer-503-when-the-policy-store-is-unreachable.md)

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
  `POLICY_DENIED`, except a request whose refusal ADR-0012 R1 decides. This exception holds only while ADR-0012 R1
  binds the change.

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

- [ADR-0012: Answer HTTP 503 when the policy store is unreachable](0012-answer-503-when-the-policy-store-is-unreachable.md)

## Context

Clients of the service branch on the cause of a refusal, and the HTTP status alone does not tell an expired token from
a denied policy.

## Decision

We will name the cause of every error response in a reason code from one closed list.

### Rules

#### Error responses

- **R1** (`api`). Every response with an HTTP status of 400 or higher has a JSON body with the field `reason`.
- **R2** (`api`). The value of `reason` is one of `TOKEN_EXPIRED`, `TOKEN_KID_MISSING`, and `POLICY_DENIED`, except in a
  response that ADR-0012 R1 decides, where it is the reason code which that rule names. This exception holds only while
  ADR-0012 R1 binds the change.

### Justification

A closed list lets a client handle every cause it can receive (R2).
````

### Message to the user

I added ADR-0012 as `Proposed`. ADR-0012 R1 holds the 503 answer and the reason code `POLICY_STORE_UNAVAILABLE`.

I also edited two existing records in place, which is possible because both are still `Proposed`:

- **ADR-0010 R3**: it now has an exception for the requests that ADR-0012 R1 decides, so the 503 wins over the 403.
- **ADR-0011 R2**: you did not mention this one, but its closed list of reason codes would have forbidden `POLICY_STORE_UNAVAILABLE`. It now has an exception for the code that ADR-0012 R1 names. @api-owner approves that record, so they should review the edit.

Each exception applies only while ADR-0012 R1 binds. Both records now link to ADR-0012.

Questions for you:

1. Who owns ADR-0012, and who approves it? I left visible placeholders for both.
2. Does a policy store that responds with an error, such as an internal server error, count as unreachable? I assumed that it does not, so only a missing or incomplete response leads to the 503. This is ADR-0012 O1, and it blocks acceptance until it is settled.

## Request 2

### File: docs/adr/0012-read-configuration-from-one-file.md

````markdown
# Read the configuration only from `/etc/token-gate/config.yaml`

## Status

Proposed

### Owner

<owner account>

### Participants and approvers

- <role>, <account>: approves the rules.

## Context

A service that reads its configuration from several sources needs an order of precedence among them, and an operator has
to check every source to find the value in effect.

## Decision

We will read the configuration of the service from `/etc/token-gate/config.yaml` alone, and stop the start when that
file is missing.

### Terms

- **configuration**: every value that an operator sets for the service and that the service's own code reads. A value
  that only the Go runtime or a library reads, such as the environment variable `GOMAXPROCS`, is not configuration.
  Neither are the policies in the policy store or the keys that verify a token signature.
- **stops the start**: the process exits before it serves a request. A package below the entry point meets a rule that
  uses this term by returning an error.

### Rules

#### Configuration source

- **R1** (`config`). The service reads its configuration from the file `/etc/token-gate/config.yaml` and from no other
  source, such as another file, an environment variable, or a command-line flag.
- **R2** (`config`). A missing `/etc/token-gate/config.yaml` stops the start.

## Consequences

Negative:

- An installation without a file at this path, such as one configured only through environment variables, no longer
  starts after an upgrade to a version that meets R2. In return, a missing file is found at the start.
- A local run needs a file at the same absolute path, because no flag or variable can name another one (R1).

## Open points

- **O1.** Does a value that only the Go runtime or a library reads from the environment, such as `GOMAXPROCS`, count as
  configuration? The record assumes that it does not. The alternative is to count it, so that R1 forbids setting it
  outside the file. The owner of this record decides. The answer affects R1.
````

### Message to the user

I added ADR-0012 as `Proposed`. ADR-0012 R1 makes `/etc/token-gate/config.yaml` the only source of configuration, and ADR-0012 R2 stops the start when the file is missing. ADR-0010 and ADR-0011 need no change.

I had only the subject of ADR-0006, not its text. Please check whether any of its rules reads a setting, such as a list of key sources, from somewhere other than this file. ADR-0006 is accepted, so a conflicting rule there would have to be replaced through a new record rather than edited.

Questions for you:

1. Who owns ADR-0012, and who approves it? I left visible placeholders for both.
2. Do environment variables that only the Go runtime or a library reads, such as `GOMAXPROCS`, count as configuration? I assumed that they do not. This is ADR-0012 O1, and it blocks acceptance until it is settled.
3. Should a file that exists but cannot be read or parsed also stop the start? You mentioned only a missing file, so the record does not decide this. If yes, I would extend ADR-0012 R2.
4. Why did you choose a single source? You gave no reason, so the Context describes the general problem with several sources. Please confirm or correct it.
