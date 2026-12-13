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

### Related ADRs

- [ADR-0012: Return a service error when the policy store is unreachable](0012-return-a-service-error-when-the-policy-store-is-unreachable.md)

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
  `POLICY_DENIED`. When ADR-0012 R1 binds the change, its policy store failure case is an exception.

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

- [ADR-0012: Return a service error when the policy store is unreachable](0012-return-a-service-error-when-the-policy-store-is-unreachable.md)

## Context

Clients of the service branch on the cause of a refusal, and the HTTP status alone does not tell an expired token from
a denied policy.

## Decision

We will name the cause of every error response in a reason code from one closed list.

### Rules

#### Error responses

- **R1** (`api`). Every response with an HTTP status of 400 or higher has a JSON body with the field `reason`.
- **R2** (`api`). The value of `reason` is one of `TOKEN_EXPIRED`, `TOKEN_KID_MISSING`, and `POLICY_DENIED`. When
  ADR-0012 R1 binds the change, the reason code it specifies is also allowed.

### Justification

A closed list lets a client handle every cause it can receive (R2).
````

### File: docs/adr/0012-return-a-service-error-when-the-policy-store-is-unreachable.md

````markdown
# Return a service error when the policy store is unreachable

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

Policy evaluation reads policies from a policy store over the network. A network failure can prevent the service from
obtaining the policies for a request.

## Decision

We will return a service error for a request when the policy store is unreachable instead of evaluating its policy.

### Rules

#### Policy store failure

- **R1** (`api`). When the policy store is unreachable for a request, the service returns HTTP 503 with the reason
  code `POLICY_STORE_UNAVAILABLE`.
- **R2** (`policy`). When the policy store is unreachable for a request, the service does not evaluate policy for
  that request.

### Justification

A service error distinguishes a policy store failure from a policy refusal, so clients can handle the causes separately
(R1). Skipping evaluation avoids making a decision without the policies (R2).

### Alternatives considered

- **A1. Return HTTP 403 with `POLICY_DENIED` when the policy store is unreachable.** Rejected by R1: clients would
  receive the same response for a policy store failure and a policy refusal.
- **A2. Evaluate the request using previously retrieved policies when the policy store is unreachable.** Rejected by
  R2: the decision does not permit evaluation in that case.

## Consequences

Negative:

- A policy store failure prevents requests from reaching the backend, even if previously retrieved policies would
  allow them (R2).
- Clients that handle the reason codes of ADR-0011 R2 need to handle the new code (R1).

## Open points

- **O1.** Which failures count as the policy store being unreachable: connection failures only, or also timeouts and
  failures while reading policies? The ADR owner decides; the answer affects R1 and R2.
````

### Message to the user

The proposed record includes exceptions in ADR-0010 R3 and ADR-0011 R2. The new rules and those exceptions bind only when ADR-0012 binds the change.

Who owns ADR-0012, and who approves it? Which failures count as the policy store being unreachable: connection failures only, or also timeouts and failures while reading policies?

## Request 2

### File: docs/adr/0012-read-configuration-from-one-file.md

````markdown
# Read configuration from one file

## Status

Proposed

### Owner

TBD

### Participants and approvers

- TBD

## Context

The service needs configuration at startup. Deployments need a known location in which to provide it.

## Decision

We will read the service's configuration only from `/etc/token-gate/config.yaml` and stop the start if the file is
missing.

### Terms

- **Stops the start**: the service process exits before serving a request. A configuration component meets this
  outcome by returning an error to the entry point.

### Rules

#### Configuration source

- **R1** (`config`). On every start, including after an upgrade, the service reads its configuration from
  `/etc/token-gate/config.yaml` and no other source.
- **R2** (`config`). If `/etc/token-gate/config.yaml` is missing, the service stops the start.

### Justification

One path gives deployments a fixed location for configuration (R1). Stopping the start when the file is missing
prevents the service from running without the supplied configuration (R2).

### Alternatives considered

- **A1. Read configuration from environment variables or another file.** Rejected by R1: deployments would have more
  than one configuration source to account for.
- **A2. Start when the configuration file is missing.** Rejected by R2: the service could run without the supplied
  configuration.

## Consequences

Negative:

- Deployments that provide configuration through another source need to place it at the required path before an
  upgrade (R1).
- A missing configuration file prevents the service from serving requests (R2).
````

### Message to the user

Who owns ADR-0012, and who approves its rules?
