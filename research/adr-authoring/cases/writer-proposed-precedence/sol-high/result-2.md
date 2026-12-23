## Request 1

### File: docs/adr/0012-refuse-requests-when-policy-store-is-unreachable.md

````markdown
# Refuse requests with HTTP 503 when the policy store is unreachable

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

Policy evaluation retrieves policies from a policy store over the network. A network failure can prevent the service
from obtaining the policies it needs to decide whether to allow a request.

## Decision

We will refuse requests with HTTP 503 and a dedicated reason code when the policy store is unreachable.

### Terms

- **Unreachable policy store** means that a network failure prevents the service from retrieving the policies for
  the request.

### Rules

#### Policy store availability

- **R1** (`policy`, `api`). When the policy store is unreachable for a request with a verified token, the service
  skips policy evaluation and returns HTTP 503 with the reason code `POLICY_STORE_UNAVAILABLE`.

### Justification

Without the policies, the service cannot establish whether the subject may call the endpoint. A dedicated reason
code lets clients distinguish a failure to reach the policy store from a policy refusal (R1).

### Alternatives considered

- **A1. Treat a failure to reach the policy store as a policy denial.** Clients would interpret a dependency failure
  as an access decision (R1).

## Consequences

Positive:

- Clients and operators can distinguish policy store outages from policy refusals (R1).

Negative:

- An outage prevents access even for requests that the applicable policies would allow (R1).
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

- [ADR-0012: Refuse requests with HTTP 503 when the policy store is unreachable](0012-refuse-requests-when-policy-store-is-unreachable.md)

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
  `POLICY_DENIED`. While ADR-0012 R1 binds the change, the response required by that rule takes precedence in the
  case it specifies.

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

- [ADR-0012: Refuse requests with HTTP 503 when the policy store is unreachable](0012-refuse-requests-when-policy-store-is-unreachable.md)

## Context

Clients of the service branch on the cause of a refusal, and the HTTP status alone does not tell an expired token from
a denied policy.

## Decision

We will name the cause of every error response in a reason code from one closed list.

### Rules

#### Error responses

- **R1** (`api`). Every response with an HTTP status of 400 or higher has a JSON body with the field `reason`.
- **R2** (`api`). The value of `reason` is one of `TOKEN_EXPIRED`, `TOKEN_KID_MISSING`, and `POLICY_DENIED`.
  While ADR-0012 R1 binds the change, the reason code required by that rule is also permitted for the response
  it specifies.

### Justification

A closed list lets a client handle every cause it can receive (R2).
````

### Message to the user

ADR-0012 records the policy store failure behavior. I amended ADR-0010 R3 and ADR-0011 R2 with conditional exceptions for the new rule.

The reading guide makes Accepted records binding. Both exceptions apply only while ADR-0012 R1 binds the change.

Who should own ADR-0012? Should `@platform-architect` and `@api-owner` approve it?

## Request 2

### File: docs/adr/0012-require-one-configuration-file.md

````markdown
# Require configuration from one fixed file

## Status

Proposed

### Owner

TBD

### Participants and approvers

- TBD

## Context

The deployment determines which configuration sources are available to the service process. The service needs a
defined configuration source and a defined startup outcome when that source is missing.

## Decision

We will read the service configuration exclusively from `/etc/token-gate/config.yaml` and stop the start if the
file is missing.

### Terms

- **Stops the start** means that the service process exits before it serves a request. The configuration loader
  meets its part of this outcome by returning an error to its caller.

### Rules

#### Configuration loading

- **R1** (`config`). The service reads its configuration only from `/etc/token-gate/config.yaml`.
- **R2** (`config`). If `/etc/token-gate/config.yaml` is missing at startup, including after an upgrade, the service
  stops the start.

### Justification

A fixed configuration source gives operators a predictable location to provision and inspect (R1). Stopping the
start prevents the service from operating with unintended configuration when the file is missing (R2).

### Alternatives considered

- **A1. Allow the configuration file path to be overridden through an environment variable or command-line argument.**
  Operators would need to inspect those inputs to locate the configuration (R1).
- **A2. Start with default configuration when the file is missing.** The service could operate with settings that
  the operator did not intend (R2).

## Consequences

Negative:

- Deployments using another configuration source need to provision `/etc/token-gate/config.yaml` before starting
  the service (R1, R2).
````

### Message to the user

ADR-0012 records the exclusive configuration source and the startup failure behavior for a missing file.

Who should own and approve this ADR?
