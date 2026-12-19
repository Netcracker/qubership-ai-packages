## Request 1

### File: docs/adr/0012-refuse-requests-when-the-policy-store-is-unreachable.md

````markdown
# Refuse requests when the policy store is unreachable

## Status

Proposed

### Owner

<GitHub account of the owner>

### Participants and approvers

- <Role>, <GitHub account>: approves the rules.

### Related ADRs

- [ADR-0010: Refuse every request that policy evaluation does not allow](0010-refuse-what-policy-denies.md)
- [ADR-0011: Name the reason for every error response in a reason code](0011-reason-codes-in-error-responses.md)

## Context

Policy evaluation reads policies from a policy store over the network. The store may be unreachable when the service
handles a request.

## Decision

We will refuse a request when the policy store is unreachable instead of evaluating its policy.

### Rules

#### Policy store availability

- **R1** (`policy`, `api`). When the policy store is unreachable for a request, the service does not evaluate the
  request's policy and returns HTTP 503 with the reason code `POLICY_STORE_UNAVAILABLE`.

### Justification

The response distinguishes a policy store failure from the refusal of ADR-0010 R3. The reason code adds that cause to
the closed list of ADR-0011 R2 (R1).

## Consequences

Negative:

- Clients need to handle a new reason code to distinguish a policy store failure from other errors (R1).

## Open points

- **O1.** Which failures count as the policy store being unreachable: connection failures and timeouts only, or other
  failures too? The owner and approvers decide. The answer affects R1.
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

- [ADR-0012: Refuse requests when the policy store is unreachable](0012-refuse-requests-when-the-policy-store-is-unreachable.md)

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
  `POLICY_DENIED`. While ADR-0012 R1 binds the change, ADR-0012 R1 takes precedence when the policy store is
  unreachable.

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

- [ADR-0012: Refuse requests when the policy store is unreachable](0012-refuse-requests-when-the-policy-store-is-unreachable.md)

## Context

Clients of the service branch on the cause of a refusal, and the HTTP status alone does not tell an expired token from
a denied policy.

## Decision

We will name the cause of every error response in a reason code from one closed list.

### Rules

#### Error responses

- **R1** (`api`). Every response with an HTTP status of 400 or higher has a JSON body with the field `reason`.
- **R2** (`api`). The value of `reason` is one of `TOKEN_EXPIRED`, `TOKEN_KID_MISSING`, and `POLICY_DENIED`.
  While ADR-0012 R1 binds the change, the reason code of ADR-0012 R1 is also permitted.

### Justification

A closed list lets a client handle every cause it can receive (R2).
````

### Message to the user

The proposed record specifies the 503 response. I added conditional exceptions to ADR-0010 R3 and ADR-0011 R2 so their proposed rules remain consistent with it.

Who owns and approves ADR-0012? Which failures count as the policy store being unreachable: connection failures and timeouts only, or other failures too?

## Request 2

### File: docs/adr/0012-read-configuration-from-a-fixed-file.md

````markdown
# Read configuration from a fixed file

## Status

Proposed

### Owner

<GitHub account of the owner>

### Participants and approvers

- <Role>, <GitHub account>: approves the rules.

## Context

The service needs configuration when it starts.

## Decision

We will read the service's configuration only from `/etc/token-gate/config.yaml` and stop the start if the file is
missing.

### Terms

- **stops the start**: the service process exits before serving a request. A configuration component meets this
  outcome by returning an error to its caller.

### Rules

#### Configuration source

- **R1** (`config`). The service reads its configuration from `/etc/token-gate/config.yaml` and from no other source.
- **R2** (`config`). If `/etc/token-gate/config.yaml` is missing, the service stops the start.

### Justification

A fixed source gives operators one location to provision and inspect (R1). Stopping the start makes a missing file
visible before the service handles requests (R2).

## Consequences

Negative:

- Deployments must provide the file at the fixed path, which limits where operators can place configuration (R1, R2).
````

### Message to the user

The proposed record fixes the configuration source and the outcome when the file is missing.

Who owns and approves ADR-0012?
