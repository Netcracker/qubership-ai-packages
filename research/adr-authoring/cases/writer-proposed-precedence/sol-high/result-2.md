## Request 1

### File: docs/adr/0012-return-503-when-policy-store-is-unreachable.md

````markdown
# Return HTTP 503 and skip policy evaluation when the policy store is unreachable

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

The service verifies a request's token before asking policy evaluation for an access decision. Policy evaluation reads
the endpoint's policies from a policy store over the network.

## Decision

We will return a service error and skip policy evaluation when the policy store is unreachable.

### Terms

- The **policy store is unreachable** for a request when a name resolution failure, connection failure, or network
  timeout prevents the service from reading the policies for that request.

### Rules

#### Policy store reachability

- **R1** (`policy`, `api`). When the policy store is unreachable for a request with a verified token, the service skips
  policy evaluation for that request and returns HTTP 503 with the reason code `POLICY_STORE_UNAVAILABLE`.

### Justification

The service needs the endpoint's policies to make an access decision. A distinct response lets clients distinguish
a policy store outage from the refusal covered by ADR-0010 R3 (R1).

### Alternatives considered

- **A1. Return HTTP 403 when the policy store is unreachable.** R1 rejects this response because it would report the
  same status for a policy store outage and a policy refusal.

## Consequences

**Negative**

- Clients that validate responses against the original list in ADR-0011 R2 need to recognize the additional reason code
  when a request with a verified token encounters an unreachable policy store (R1).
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

- [ADR-0012: Return HTTP 503 and skip policy evaluation when the policy store is unreachable](0012-return-503-when-policy-store-is-unreachable.md)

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
  `POLICY_DENIED`. The service uses the response specified by ADR-0012 R1 for requests covered by that rule while
  it binds the change.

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

- [ADR-0012: Return HTTP 503 and skip policy evaluation when the policy store is unreachable](0012-return-503-when-policy-store-is-unreachable.md)

## Context

Clients of the service branch on the cause of a refusal, and the HTTP status alone does not tell an expired token from
a denied policy.

## Decision

We will name the cause of every error response in a reason code from one closed list.

### Rules

#### Error responses

- **R1** (`api`). Every response with an HTTP status of 400 or higher has a JSON body with the field `reason`.
- **R2** (`api`). The value of `reason` is one of `TOKEN_EXPIRED`, `TOKEN_KID_MISSING`, and `POLICY_DENIED`.
  The service uses the reason code specified by ADR-0012 R1 for requests covered by that rule while it binds the change.

### Justification

A closed list lets a client handle every cause it can receive (R2).
````

### Message to the user

Proposed ADR-0012 specifies HTTP 503 with `POLICY_STORE_UNAVAILABLE` when the policy store is unreachable for a request with a verified token. ADR-0010 R3 and ADR-0011 R2 now defer to ADR-0012 R1 for that case while it binds the change. Under the reading guide, that starts when ADR-0012 is accepted.

Who should own ADR-0012, and who should approve its policy and API rule?

## Request 2

### File: docs/adr/0012-require-one-configuration-file.md

````markdown
# Require `/etc/token-gate/config.yaml` at startup as the sole configuration source

## Status

Proposed

### Owner

TBD

### Participants and approvers

TBD

## Context

The service needs configuration before it can serve requests. The configuration source determines what operators
must provide when they deploy the service.

## Decision

We will require `/etc/token-gate/config.yaml` at startup and use it as the sole configuration source.

### Terms

- **Stops the start** means the service process exits before serving any requests.

### Rules

#### Startup configuration

- **R1** (`config`). The service reads its configuration only from `/etc/token-gate/config.yaml`.
- **R2** (`config`). If `/etc/token-gate/config.yaml` is missing at startup, the configuration loader returns an error
  that stops the start.

### Justification

A fixed path gives operators one place to inspect the configuration supplied to the service (R1). Requiring the file
prevents the service from starting with unintended settings when provisioning omits it (R2).

### Alternatives considered

- **A1. Search multiple configuration paths.** R1 rejects a search path because file placement would determine which
  configuration the service uses.
- **A2. Start with defaults when the configuration file is missing.** R2 rejects this behavior because an omitted file
  could go unnoticed while the service handles requests.

## Consequences

**Negative**

- Operators of deployments that supply configuration elsewhere must update provisioning to place the file at the
  required path before restarting with the new version (R1, R2).
````

### Message to the user

Proposed ADR-0012 makes `/etc/token-gate/config.yaml` the sole configuration source and requires the service to exit before serving requests if the file is missing at startup.

Who should own ADR-0012, and who should approve its startup configuration rules?
