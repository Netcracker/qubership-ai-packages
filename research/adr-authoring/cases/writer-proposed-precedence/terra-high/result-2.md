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
  `POLICY_DENIED`. While ADR-0012 R1 binds the change, its rule for an unreachable policy store takes precedence.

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
- **R2** (`api`). The value of `reason` is one of `TOKEN_EXPIRED`, `TOKEN_KID_MISSING`, and `POLICY_DENIED`.
  While ADR-0012 R1 binds the change, its reason code for an unreachable policy store takes precedence.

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

- Owner and approvers: TBD.

### Related ADRs

- [ADR-0010: Refuse every request that policy evaluation does not allow](0010-refuse-what-policy-denies.md)
- [ADR-0011: Name the reason for every error response in a reason code](0011-reason-codes-in-error-responses.md)

## Context

Policy evaluation reads policies from a policy store over the network. Clients use reason codes to distinguish causes
of error responses.

## Decision

We will return a service error instead of evaluating policy when the policy store is unreachable.

### Rules

#### Policy store availability

- **R1** (`policy`, `api`). When the policy store is unreachable for a request, the service does not evaluate policy
  for that request and returns HTTP 503 with the reason code `POLICY_STORE_UNAVAILABLE`.

### Justification

A distinct service error lets clients distinguish a policy store failure from a policy denial (R1).

### Alternatives considered

- **A1. Return HTTP 403 with `POLICY_DENIED` when the policy store is unreachable.** Rejected by R1: clients could not
  distinguish the store failure from a policy denial.

## Consequences

Negative:

- Clients that handle a closed list of reason codes need to handle `POLICY_STORE_UNAVAILABLE` (R1).

## Open points

- **O1.** What failures count as the policy store being unreachable for R1: only a failed connection, or also a timeout
  or a failed response? The owner decides.
````

### Message to the user

The proposed record adds the service error. I also added conditional exceptions to ADR-0010 R3 and ADR-0011 R2, so the proposed rules do not conflict when ADR-0012 binds a change.

Who owns and approves ADR-0012? Which policy store failures count as unreachable: a failed connection only, or also a timeout or failed response? The open point blocks acceptance.

## Request 2

### File: docs/adr/0012-read-configuration-from-a-fixed-file.md

````markdown
# Read configuration from a fixed file

## Status

Proposed

### Owner

TBD

### Participants and approvers

- Owner and approvers: TBD.

## Context

The service needs configuration at startup.

## Decision

We will read the service configuration only from `/etc/token-gate/config.yaml` and stop the start if the file is
missing.

### Terms

- **stops the start**: the service process exits before it serves a request. A configuration component meets this
  outcome by returning an error to its caller.

### Rules

#### Configuration source

- **R1** (`config`). The service reads its configuration from `/etc/token-gate/config.yaml` and from no other source.
- **R2** (`config`). If `/etc/token-gate/config.yaml` is missing, the service stops the start.

### Justification

A fixed source gives operators one location to provision and inspect (R1). Stopping the start when the file is missing
prevents the service from starting without that configuration (R2).

### Alternatives considered

- **A1. Read configuration from a path selected at startup.** Rejected by R1: operators would need to establish which
  path each instance uses.
- **A2. Start with defaults when the configuration file is missing.** Rejected by R2: the service could start without
  the configuration operators intended to provide.

## Consequences

Negative:

- Installations must provide the configuration at the fixed path; a missing file stops the start (R1, R2).
````

### Message to the user

The proposed record specifies the fixed configuration source and the missing-file behavior.

Who owns and approves ADR-0012?
