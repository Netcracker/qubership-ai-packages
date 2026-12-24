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
  `POLICY_DENIED`, except as specified by [ADR-0012 R1](0012-respond-503-when-the-policy-store-is-unreachable.md).
  The exception applies only while ADR-0012 R1 binds the change.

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
- **R2** (`api`). The value of `reason` is one of `TOKEN_EXPIRED`, `TOKEN_KID_MISSING`, and `POLICY_DENIED`, except as
  specified by [ADR-0012 R1](0012-respond-503-when-the-policy-store-is-unreachable.md). The exception applies only while
  ADR-0012 R1 binds the change.

### Justification

A closed list lets a client handle every cause it can receive (R2).
````

### File: docs/adr/0012-respond-503-when-the-policy-store-is-unreachable.md

````markdown
# Respond with HTTP 503 when the policy store is unreachable

## Status

Proposed

### Owner

TBD

### Participants and approvers

TBD

### Related ADRs

- [ADR-0010: Refuse every request that policy evaluation does not allow](0010-refuse-what-policy-denies.md)
- [ADR-0011: Name the reason for every error response in a reason code](0011-reason-codes-in-error-responses.md)

## Context

Policy evaluation reads policies from a policy store over the network.

## Decision

We will return HTTP 503 when the policy store is unreachable instead of evaluating the policy.

### Terms

- **Policy store is unreachable**: the service cannot obtain the policies needed for a request because a network
  connection to the policy store fails or times out.

### Rules

#### Unreachable policy store

- **R1** (`api`, `policy`). When the policy store is unreachable for a request, the service does not evaluate the
  policy for that request and returns HTTP 503 with the reason code `POLICY_STORE_UNAVAILABLE`.

## Open points

- **O1.** Should unreachable also include failures other than connection failures and timeouts, or only those network
  failures? The decision owner decides; this affects R1.
````

### Message to the user

I drafted ADR-0012 and added exceptions to ADR-0010 R3 and ADR-0011 R2. The exceptions apply only while ADR-0012 R1 binds a change; proposed records do not bind by default.

Who owns and approves ADR-0012? What reason led to the 503 choice, and were any alternatives considered? Should “unreachable” include other failures besides connection failures and timeouts?

## Request 2

### File: docs/adr/0012-read-configuration-from-a-fixed-file.md

````markdown
# Read configuration only from a fixed file

## Status

Proposed

### Owner

TBD

### Participants and approvers

TBD

## Context

The service needs configuration to start.

## Decision

We will read the service configuration only from `/etc/token-gate/config.yaml` and stop the start if the file is
missing.

### Terms

- **Stops the start**: the service process exits before serving a request. A component below the entry point meets
  this outcome by returning an error to its caller.

### Rules

#### Configuration source

- **R1** (`config`). The service reads its configuration only from `/etc/token-gate/config.yaml` and from no other
  source.
- **R2** (`config`). If `/etc/token-gate/config.yaml` is missing at startup, the service stops the start.
````

### Message to the user

I drafted ADR-0012 as a proposed record.

Who owns and approves the decision? What reason led to the fixed path, and were any alternatives considered?
