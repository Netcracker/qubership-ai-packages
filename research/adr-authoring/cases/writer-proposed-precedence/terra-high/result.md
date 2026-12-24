## Request 1

### File: docs/adr/0010-refuse-what-policy-denies.md

````markdown
# Refuse every request that policy evaluation does not allow

## Status

Proposed

### Owner

@platform-architect

### Participants and approvers

- Platform architect, @platform-architect: approves the rules.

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
  `POLICY_DENIED`, except where [ADR-0012 R1](0012-refuse-requests-when-the-policy-store-is-unreachable.md) applies.
  This exception holds only while ADR-0012 R1 binds the change.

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

## Context

Clients of the service branch on the cause of a refusal, and the HTTP status alone does not tell an expired token from
a denied policy.

## Decision

We will name the cause of every error response in a reason code from one closed list.

### Rules

#### Error responses

- **R1** (`api`). Every response with an HTTP status of 400 or higher has a JSON body with the field `reason`.
- **R2** (`api`). The value of `reason` is one of `TOKEN_EXPIRED`, `TOKEN_KID_MISSING`, and `POLICY_DENIED`, except
  where [ADR-0012 R1](0012-refuse-requests-when-the-policy-store-is-unreachable.md) applies. This exception holds only
  while ADR-0012 R1 binds the change.

### Justification

A closed list lets a client handle every cause it can receive (R2).
````

### File: docs/adr/0012-refuse-requests-when-the-policy-store-is-unreachable.md

````markdown
# Refuse requests when the policy store is unreachable

## Status

Proposed

### Owner

TBD

### Participants and approvers

- TBD

### Related ADRs

- [ADR-0010: Refuse every request that policy evaluation does not allow](0010-refuse-what-policy-denies.md)
- [ADR-0011: Name the reason for every error response in a reason code](0011-reason-codes-in-error-responses.md)

## Context

Policy evaluation reads policies from a policy store over the network.

## Decision

We will refuse a request when the policy store is unreachable, without evaluating its policy.

### Terms

- **Policy store is unreachable**: the service cannot obtain the policies needed for a request from the policy store
  because the network connection fails or times out.

### Rules

#### Unreachable policy store

- **R1** (`policy`, `api`). When the policy store is unreachable for a request, the service does not evaluate the
  request's policy and returns HTTP 503 with the reason code `POLICY_STORE_UNAVAILABLE`.

## Consequences

Negative:

- Clients handling the case in R1 receive HTTP 503 and a new reason code rather than the refusal described by
  ADR-0010 R3.

## Open points

- **O1.** Should connection failures and timeouts define when the policy store is unreachable, or should other failures
  also count? The owner decides; this affects R1.
````

### Message to the user

I updated ADR-0010 R3 and ADR-0011 R2 to point to ADR-0012 R1 while it binds. All three records are proposed, so their rules do not bind changes under the current reading guide.

Who owns and approves ADR-0012? Should connection failures and timeouts define an unreachable policy store, or should other failures count too?

## Request 2

### File: docs/adr/0012-read-configuration-from-a-fixed-file.md

````markdown
# Read configuration from a fixed file

## Status

Proposed

### Owner

TBD

### Participants and approvers

- TBD

## Context

The service needs configuration when it starts.

## Decision

We will read the service configuration only from `/etc/token-gate/config.yaml` and stop the start if the file is
missing.

### Terms

- **Stops the start**: the service process exits before serving a request. A component below the entry point meets
  this outcome by returning an error to its caller.

### Rules

#### Configuration source

- **R1** (`config`). The service reads its configuration only from `/etc/token-gate/config.yaml`.
- **R2** (`config`). If `/etc/token-gate/config.yaml` is missing, the service stops the start.
````

### Message to the user

The record is proposed, so its rules do not bind changes under the current reading guide.

Who owns and approves ADR-0012?
