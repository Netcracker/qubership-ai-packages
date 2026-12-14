## Request 1

### File: docs/adr/0012-return-503-when-the-policy-store-is-unreachable.md

````markdown
# Return HTTP 503 and skip policy evaluation when the policy store is unreachable

## Status

Proposed

### Owner

<GitHub account of the ADR owner>

### Participants and approvers

- <Approver role and GitHub account> approves R1.

### Related ADRs

- [ADR-0010: Refuse every request that policy evaluation does not allow](0010-refuse-what-policy-denies.md)
- [ADR-0011: Name the reason for every error response in a reason code](0011-reason-codes-in-error-responses.md)

## Context

The service verifies the request's token before it checks whether the subject may call the endpoint. Policy evaluation
depends on policies from a store that the service accesses over the network.

## Decision

We will skip policy evaluation when the policy store is unreachable and return HTTP 503 with a reason code that
identifies the outage.

### Terms

- The policy store is **unreachable** when a network failure prevents the service from receiving a complete response
  to its request for the endpoint's policies.

### Rules

#### Policy store outages

- **R1** (`policy`, `api`). If the policy store is unreachable when the service fetches policies for a request with a
  verified token, the service skips policy evaluation and returns HTTP 503 with the reason code
  `POLICY_STORE_UNAVAILABLE`.

### Justification

Policy evaluation needs the endpoint's policies to make an access decision. The status and reason code let clients
distinguish a store outage from the refusal covered by ADR-0010 R3 (R1).

### Alternatives considered

- **A1. Return HTTP 403 with `POLICY_DENIED` when the policy store is unreachable.** R1 rejects this response because
  it gives clients the same result for a store outage and a policy denial.
- **A2. Evaluate the request against a cached copy of the endpoint's policies when the store is unreachable.** R1
  rejects this approach because the cached policies may omit a recent access change.

## Consequences

**Negative**

- During a store outage, requests with verified tokens fail even if the endpoint's policies would have allowed them
  (R1).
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

- [ADR-0012: Return HTTP 503 and skip policy evaluation when the policy store is unreachable](0012-return-503-when-the-policy-store-is-unreachable.md)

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
  `POLICY_DENIED`. The response covered by ADR-0012 R1 is exempt from this rule only while ADR-0012 R1 binds the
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

- [ADR-0012: Return HTTP 503 and skip policy evaluation when the policy store is unreachable](0012-return-503-when-the-policy-store-is-unreachable.md)

## Context

Clients of the service branch on the cause of a refusal, and the HTTP status alone does not tell an expired token from
a denied policy.

## Decision

We will name the cause of every error response in a reason code. R2 defines the closed list and its exception.

### Rules

#### Error responses

- **R1** (`api`). Every response with an HTTP status of 400 or higher has a JSON body with the field `reason`.
- **R2** (`api`). The value of `reason` is one of `TOKEN_EXPIRED`, `TOKEN_KID_MISSING`, and `POLICY_DENIED`.
  The response covered by ADR-0012 R1 is exempt from this list only while ADR-0012 R1 binds the change.

### Justification

A closed list lets a client handle every cause it can receive (R2).
````

### Message to the user

Proposed ADR-0012 skips policy evaluation and returns HTTP 503 with `POLICY_STORE_UNAVAILABLE` when a network failure prevents the service from receiving the policy store’s complete response. I added exceptions to the HTTP 403 rule in ADR-0010 R3 and the closed reason-code list in ADR-0011 R2. Both exceptions apply only while ADR-0012 R1 binds the change.

Who should own ADR-0012? Should `@platform-architect` and `@api-owner` approve R1?

## Request 2

### File: docs/adr/0012-require-a-single-configuration-file.md

````markdown
# Read configuration only from `/etc/token-gate/config.yaml` and stop the start if the file is missing

## Status

Proposed

### Owner

<GitHub account of the ADR owner>

### Participants and approvers

- <Approver role and GitHub account> approves R1.

## Context

A deployment needs a predictable location for the service's configuration. That location determines where operators
place the file and where they look for the settings the service reads.

## Decision

We will require one configuration file at a fixed path for the service to start.

### Terms

- **Stops the start** means the service process exits before it serves any requests.

### Rules

#### Configuration source

- **R1** (`config`). The service reads its configuration only from `/etc/token-gate/config.yaml`. If that file is
  missing at startup, the service stops the start.

### Implementation notes

Adds no requirement. The configuration loader can return a missing-file error to the entry point so the entry point
can stop the start.

### Justification

A single source gives operators one place to inspect the settings the service reads. Stopping the start prevents the
service from handling requests before the operator has supplied the configuration file (R1).

### Alternatives considered

- **A1. Accept a command-line option that selects a different configuration file.** R1 rejects this option because the
  file the service reads would depend on how the process was launched.
- **A2. Start with built-in settings when the configuration file is missing.** R1 rejects this behavior because a
  deployment that omitted the file could begin serving requests.

## Consequences

**Negative**

- Instances that need different configuration files must see different files at the same path, for example through
  separate container mounts (R1).
````

### Message to the user

Proposed ADR-0012 makes `/etc/token-gate/config.yaml` the sole configuration source. If the file is missing at startup, the process exits before serving requests.

Who should own ADR-0012, and who should approve R1?
