## Request 1

### File: docs/adr/0012-return-503-when-the-policy-store-is-unreachable.md

````markdown
# Return HTTP 503 without evaluating the policy when the policy store is unreachable

## Status

Proposed

### Owner

<GitHub account of the owner>

### Participants and approvers

- <Role>, <GitHub account>: approves <scope of approval>.

### Related ADRs

- [ADR-0010: Refuse every request that policy evaluation does not allow](0010-refuse-what-policy-denies.md)
- [ADR-0011: Name the reason for every error response in a reason code](0011-reason-codes-in-error-responses.md)

## Context

The service verifies the request's token before it checks whether the subject may call the endpoint. Policy evaluation
reads the endpoint's policies from the policy store over the network. A network failure can prevent the service from
obtaining a policy decision.

## Decision

We will skip policy evaluation and return HTTP 503 when the service cannot reach the policy store for a request with
a verified token.

### Rules

#### Policy store reachability

- **R1** (`policy`, `api`). When the service cannot reach the policy store to read the endpoint's policies for a
  request with a verified token, it skips policy evaluation for that request and returns HTTP 503 with the reason
  code `POLICY_STORE_UNAVAILABLE`.

### Justification

Clients branch on the cause of a refusal. A distinct reason code lets them distinguish a failure to reach the policy
store from a denial by policy evaluation (R1).

### Alternatives considered

- **A1. Return HTTP 403 when the policy store is unreachable.** R1 overrides the refusal rule in ADR-0010 R3 for
  this case. HTTP 403 would report a denial even though the service could not obtain a policy decision.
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

- [ADR-0012: Return HTTP 503 without evaluating the policy when the policy store is unreachable](0012-return-503-when-the-policy-store-is-unreachable.md)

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
  `POLICY_DENIED`. The response for an unreachable policy store under ADR-0012 R1 is an exception.
  This exception applies only while ADR-0012 R1 binds the change.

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

- [ADR-0012: Return HTTP 503 without evaluating the policy when the policy store is unreachable](0012-return-503-when-the-policy-store-is-unreachable.md)

## Context

Clients of the service branch on the cause of a refusal, and the HTTP status alone does not tell an expired token from
a denied policy.

## Decision

We will name the cause of every error response in a reason code from one closed list.

### Rules

#### Error responses

- **R1** (`api`). Every response with an HTTP status of 400 or higher has a JSON body with the field `reason`.
- **R2** (`api`). The value of `reason` is one of `TOKEN_EXPIRED`, `TOKEN_KID_MISSING`, and `POLICY_DENIED`.
  The reason code for an unreachable policy store under ADR-0012 R1 is an exception to this list.
  This exception applies only while ADR-0012 R1 binds the change.

### Justification

A closed list lets a client handle every cause it can receive (R2).
````

### Message to the user

I drafted ADR-0012 and added exceptions to ADR-0010 R3 for the HTTP 403 response and ADR-0011 R2 for the closed list of reason codes. Both exceptions take effect when ADR-0012 is accepted.

Who owns ADR-0012? Who participates and approves it, and what does each approver approve? Please provide their roles and GitHub accounts.

## Request 2

### File: docs/adr/0012-read-configuration-only-from-etc-token-gate-config-yaml.md

````markdown
# Read configuration only from `/etc/token-gate/config.yaml` and stop the start if the file is missing

## Status

Proposed

### Owner

<GitHub account of the owner>

### Participants and approvers

- <Role>, <GitHub account>: approves <scope of approval>.

## Context

The service checks each request's token and uses policy evaluation to decide whether to forward the request to the
backend.

## Decision

We will use `/etc/token-gate/config.yaml` as the service's sole source of configuration and stop the start if the
file is missing.

### Terms

- **Stops the start**: the service process exits before serving any request. The configuration loader stops the start
  by returning an error to the caller that starts the service.

### Rules

#### Configuration at startup

- **R1** (`config`). The service reads its configuration only from `/etc/token-gate/config.yaml`. If that file is
  missing, the service stops the start.
````

### Message to the user

I drafted ADR-0012 with one rule for the configuration source and the missing-file behavior. I interpreted “stops the start” to mean the process exits before serving any request.

Who owns ADR-0012? Who participates and approves it, and what does each approver approve? Please provide their roles and GitHub accounts.
