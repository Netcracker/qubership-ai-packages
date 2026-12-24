## Request 1

### File: docs/adr/0012-return-503-when-policy-store-is-unreachable.md

````markdown
# Return HTTP 503 when the policy store is unreachable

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

We will return HTTP 503 with its own reason code, without evaluating the policy, when the policy store is unreachable.

### Terms

- **unreachable**: the policy store is unreachable for a request when the read of the policies for that request gets no
  response within `<read timeout>`, for example because the connection is refused.

### Rules

#### Unreachable policy store

- **R1** (`policy`, `api`). When the policy store is unreachable for a request, the service does not evaluate the policy
  for that request and returns HTTP 503 with the reason code `POLICY_STORE_UNAVAILABLE`.

### Alternatives considered

- **A1. Return HTTP 403 with `POLICY_DENIED` when the policy store is unreachable.** The response would report a denial
  although no policy was evaluated. R1 rejects this option.

## Consequences

Negative:

- While the policy store is unreachable for a request, the request fails even if the policy would allow it (R1).

## Open points

- **O1.** What is the value of `<read timeout>`? The owner of this record decides. Affects R1.
- **O2.** Is the policy store also unreachable when it responds with an error or with data that policy evaluation cannot
  read? The answers are "yes, R1 applies" and "no, only a missing response counts". The owner of this record decides.
  Affects R1.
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

- [ADR-0012: Return HTTP 503 when the policy store is unreachable](0012-return-503-when-policy-store-is-unreachable.md)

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
  `POLICY_DENIED`, except where ADR-0012 R1 applies. This exception holds only while ADR-0012 R1 binds the change.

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

- [ADR-0012: Return HTTP 503 when the policy store is unreachable](0012-return-503-when-policy-store-is-unreachable.md)

## Context

Clients of the service branch on the cause of a refusal, and the HTTP status alone does not tell an expired token from
a denied policy.

## Decision

We will name the cause of every error response in a reason code from one closed list, with the exception that R2 names.

### Rules

#### Error responses

- **R1** (`api`). Every response with an HTTP status of 400 or higher has a JSON body with the field `reason`.
- **R2** (`api`). The value of `reason` is one of `TOKEN_EXPIRED`, `TOKEN_KID_MISSING`, and `POLICY_DENIED`, except in
  the response that ADR-0012 R1 requires. This exception holds only while ADR-0012 R1 binds the change.

### Justification

A closed list lets a client handle every cause it can receive (R2).
````

### Message to the user

I added ADR-0012 as `Proposed` and edited two other `Proposed` records so that they don't contradict it:

- **ADR-0010 R3:** it now has an exception for the case in ADR-0012 R1. The title and Decision sentence still hold.
- **ADR-0011 R2:** its closed list did not allow `POLICY_STORE_UNAVAILABLE`, so it has the same kind of exception. I also qualified the Decision sentence of ADR-0011.
- **Links:** both records now list ADR-0012 under Related ADRs.

None of the three records binds a change yet, because the reading guide leaves binding to `Accepted` records.

Questions for you:

1. Who owns ADR-0012, and who approves it?
2. How long does a read of the policy store wait before the store counts as unreachable (ADR-0012 O1)?
3. Does an error or unreadable response from the store count as unreachable (ADR-0012 O2)?
4. Would you rather add `POLICY_STORE_UNAVAILABLE` to the list in ADR-0011 R2? That keeps one complete list for clients, and it is easy to do while ADR-0011 is `Proposed`. @api-owner should agree to either form.
5. Why 503 rather than 403? The objection in ADR-0012 A1 is my inference, so please correct it or add your reason.

## Request 2

### File: docs/adr/0012-read-configuration-from-one-file.md

````markdown
# Read configuration only from `/etc/token-gate/config.yaml`

## Status

Proposed

### Owner

<owner account>

### Participants and approvers

- <role>, <approver account>: approves the rules.

## Context

token-gate is a Go service. Such a service can take settings from files, environment variables, and command-line flags.

## Decision

We will read the configuration of the service only from `/etc/token-gate/config.yaml`, and stop the start when that
file is missing.

### Terms

- **configuration**: every value that an operator sets to change what the service does.
- **stops the start**: the process exits before it serves a request. Code below the entry point meets this by returning
  an error.

### Rules

#### Configuration file

- **R1** (`verify`, `policy`, `api`, `config`). The service reads its configuration only from
  `/etc/token-gate/config.yaml`.
- **R2** (`config`). A missing `/etc/token-gate/config.yaml` stops the start.

### Implementation notes

Adds no requirement. Load the file in `internal/config`, and pass the loaded values to the other packages.

## Consequences

Negative:

- An operator cannot set or override a value with an environment variable or a command-line flag (R1).
- An installation without the file stops the start after an upgrade, even if it ran before (R2).
- Running the whole service, in development or in a test, requires a file at that absolute path (R1, R2).

## Open points

- **O1.** Do environment variables that the Go runtime and libraries read, such as `HTTP_PROXY`, `SSL_CERT_FILE`, and
  `GOMAXPROCS`, count as configuration? The answers are "yes, R1 forbids their effect" and "no, R1 covers only the
  settings that token-gate defines". The owner of this record decides. Affects R1.
````

### Message to the user

I added ADR-0012 as `Proposed`.

Before you accept it, check `0006-trusted-key-sources.md`. I know only that it is about which key sources verify a token signature. If one of its rules takes a key source from an environment variable, a flag, or another configuration file, it conflicts with ADR-0012 R1. Because ADR-0006 is `Accepted`, ADR-0012 would then have to replace that rule.

Questions for you:

1. Who owns this record, and who approves it?
2. Do variables such as `HTTP_PROXY` and `SSL_CERT_FILE` count as configuration (ADR-0012 O1)?
3. Why a single file with no overrides? The record has no Justification or alternatives because you gave no reason and named no competing option.
4. Does any existing installation set values through environment variables or flags? Under ADR-0012 R1 those values stop taking effect, so move them into the file before the upgrade.
