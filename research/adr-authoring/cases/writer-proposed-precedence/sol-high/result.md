## Request 1

### File: docs/adr/0012-refuse-requests-when-policy-store-is-unreachable.md

````markdown
# Refuse requests with HTTP 503 when the policy store is unreachable

## Status

Proposed

### Owner

<GitHub account>

### Participants and approvers

- Platform architect, @platform-architect: approves the policy rule.
- API owner, @api-owner: approves the HTTP response rule.

### Related ADRs

- [ADR-0010: Refuse every request that policy evaluation does not allow](0010-refuse-what-policy-denies.md)
- [ADR-0011: Name the reason for every error response in a reason code](0011-reason-codes-in-error-responses.md)

## Context

Policy evaluation depends on a network connection to the policy store. A network failure can prevent the service
from obtaining the policies of the endpoint the request calls.

## Decision

We will refuse requests with HTTP 503 when the policy store is unreachable and skip policy evaluation for those
requests.

### Terms

- **Unreachable policy store**: a policy store from which the service cannot retrieve the policies for a request
  because communication over the network fails.

### Rules

#### Policy evaluation

- **R1** (`policy`). When the policy store is unreachable, the service skips policy evaluation for a request with
  a verified token.

#### Error responses

- **R2** (`api`). When the policy store is unreachable, the service refuses a request with a verified token with
  HTTP 503 and the reason code `POLICY_STORE_UNAVAILABLE`.

### Justification

The service needs the endpoint's policies to make an access decision (R1). A distinct HTTP response lets clients
distinguish a policy store failure from the policy denial covered by ADR-0010 R3 (R2). The reason code requires an
exception to the list in ADR-0011 R2.

### Alternatives considered

- **A1. Report a policy store failure as a policy denial.** Clients would handle a network failure as a denial
  of access (R2).
- **A2. Evaluate a fallback policy when the policy store is unreachable.** The fallback policy could produce a
  different access decision from the policy stored for the endpoint (R1).

## Consequences

Negative:

- A policy store outage makes protected endpoints unavailable even when their backends remain healthy (R1, R2).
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
  `POLICY_DENIED`. A request covered by ADR-0012 R2 is an exception only while ADR-0012 R2 binds the change.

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
  While ADR-0012 R2 binds the change, the reason code it requires is also permitted solely for the response it
  governs.

### Justification

A closed list lets a client handle every cause it can receive (R2).
````

### Message to the user

ADR-0012 records the policy store failure behavior with status `Proposed`.

I also amended two existing proposed rules.

- ADR-0010 R3 gives precedence to the HTTP response required by ADR-0012 R2.
- ADR-0011 R2 permits the additional reason code for the case governed by ADR-0012 R2.

Both exceptions are conditional on ADR-0012 R2 binding the change.

Who should own ADR-0012? Should `@platform-architect` and `@api-owner` approve the policy and API rules respectively?

## Request 2

### File: docs/adr/0012-load-configuration-from-fixed-file.md

````markdown
# Load configuration exclusively from a required file at `/etc/token-gate/config.yaml`

## Status

Proposed

### Owner

<GitHub account>

### Participants and approvers

- <Role>, <GitHub account>: approves the configuration rules.

## Context

The choice of configuration source determines how deployments supply the service's settings at start.

## Decision

We will use one required configuration file at a fixed path.

### Terms

- **Stops the start**: the service process exits before serving any request. The configuration loader meets this
  requirement by returning an error that causes the start to stop.

### Rules

#### Configuration loading

- **R1** (`config`). The service reads its configuration exclusively from `/etc/token-gate/config.yaml`.
- **R2** (`config`). When `/etc/token-gate/config.yaml` is missing, the service stops the start.

### Justification

A fixed configuration source lets operators locate the service's configuration without inspecting startup options
or resolving precedence between sources (R1). Stopping the start makes an omitted configuration file apparent
before the service handles requests (R2).

### Alternatives considered

- **A1. Select the configuration file through a command-line option or environment variable.** Operators would
  need to inspect the startup options to locate the file (R1).
- **A2. Start with fallback configuration when the file is missing.** The service could accept requests with
  unintended settings (R2).

## Consequences

Negative:

- Deployments that store configuration elsewhere need to change where they provide it before starting the service
  (R1, R2).
````

### Message to the user

ADR-0012 records the exclusive configuration source and the startup behavior when the file is missing. Its status is `Proposed`.

Who should own ADR-0012, and who should approve the configuration decision?
