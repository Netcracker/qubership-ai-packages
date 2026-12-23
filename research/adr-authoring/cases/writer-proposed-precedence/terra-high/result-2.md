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

- [ADR-0012: Return an unavailable response when the policy store is unreachable](0012-return-unavailable-when-policy-store-is-unreachable.md)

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
  `POLICY_DENIED`. While ADR-0012 R1 binds the change, its policy store unavailability response takes precedence.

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

- [ADR-0012: Return an unavailable response when the policy store is unreachable](0012-return-unavailable-when-policy-store-is-unreachable.md)

## Context

Clients of the service branch on the cause of a refusal, and the HTTP status alone does not tell an expired token from
a denied policy.

## Decision

We will name the cause of every error response in a reason code from one closed list.

### Rules

#### Error responses

- **R1** (`api`). Every response with an HTTP status of 400 or higher has a JSON body with the field `reason`.
- **R2** (`api`). The value of `reason` is one of `TOKEN_EXPIRED`, `TOKEN_KID_MISSING`, and `POLICY_DENIED`.
  While ADR-0012 R1 binds the change, its policy store unavailability response is an exception.

### Justification

A closed list lets a client handle every cause it can receive (R2).
````

### File: docs/adr/0012-return-unavailable-when-policy-store-is-unreachable.md

````markdown
# Return an unavailable response when the policy store is unreachable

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

Policy evaluation reads policies from a policy store over the network. A network failure can prevent the service
from obtaining policies for a request.

## Decision

We will return an unavailable response for a request when the policy store is unreachable, without evaluating its
policy.

### Rules

#### Policy store unavailability

- **R1** (`policy`, `api`). When the policy store is unreachable for a request with a verified token, the service
  skips policy evaluation and returns HTTP 503 with the reason code `POLICY_STORE_UNAVAILABLE`. This response takes
  precedence over the refusal response of ADR-0010 R3.

### Justification

The unavailable response distinguishes a failure to obtain policies from a policy decision (R1).

### Alternatives considered

- **A1. Return HTTP 403 with `POLICY_DENIED` when the policy store is unreachable.** R1 rejects this response, which
  would report a policy denial when policy evaluation did not take place.

## Consequences

Negative:

- Requests cannot be evaluated during a policy store outage (R1). The response identifies the outage to clients.

## Open points

- **O1.** Which failures count as the policy store being unreachable: connection failures alone, or also timeouts and
  other failures to retrieve policies? The decision owner decides; the answer affects R1.
````

### Message to the user

ADR-0012 is proposed. I added exceptions to ADR-0010 R3 and ADR-0011 R2 for the new response; those exceptions apply while ADR-0012 R1 binds the change.

Who owns and approves ADR-0012? Which failures should count as the policy store being unreachable: connection failures alone, or also timeouts and other retrieval failures? That open point blocks acceptance.

## Request 2

### File: docs/adr/0012-read-configuration-from-a-single-file.md

````markdown
# Read configuration from a single file

## Status

Proposed

### Owner

TBD

### Participants and approvers

- TBD

## Context

The service needs configuration to start.

## Decision

We will read the service's configuration only from `/etc/token-gate/config.yaml` and stop the start if the file is
missing.

### Terms

- **stops the start**: the service process exits before it serves a request. A configuration component below the
  entry point meets this outcome by returning an error to its caller.

### Rules

#### Configuration source

- **R1** (`config`). The service reads its configuration only from `/etc/token-gate/config.yaml` and from no other
  configuration source.
- **R2** (`config`). If `/etc/token-gate/config.yaml` is missing at startup, the service stops the start.

### Justification

A single configuration source gives operators one location to inspect for the service's configuration (R1).
Stopping the start when the file is missing prevents the service from running without that source (R2).

### Alternatives considered

- **A1. Read configuration from a file selected at startup.** R1 excludes a different file path.
- **A2. Start with defaults when the configuration file is missing.** R2 requires the service to stop the start.

## Consequences

Negative:

- Deployments must provide the file at the fixed path (R1, R2). In return, operators have one location to inspect for
  configuration.
````

### Message to the user

ADR-0012 is proposed. Who owns the record, and who approves its rules?
