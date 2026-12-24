## Request 1

### File: docs/adr/0012-return-503-when-the-policy-store-is-unreachable.md

````markdown
# Skip policy evaluation and return HTTP 503 when the policy store is unreachable

## Status

Proposed

### Owner

<GitHub account of the owner>

### Participants and approvers

- <Role>, <GitHub account>: approves <scope>.

### Related ADRs

- [ADR-0010: Refuse every request that policy evaluation does not allow](0010-refuse-what-policy-denies.md)
- [ADR-0011: Name the reason for every error response in a reason code](0011-reason-codes-in-error-responses.md)

## Context

For each request with a verified token, the service retrieves the endpoint's policies from the policy store over the
network. If the service cannot reach the store, it lacks the policies it needs to decide whether to forward the request.

## Decision

We will skip policy evaluation and return HTTP 503 with a reason code specific to the unreachable policy store.

### Terms

- **Policy store is unreachable**: the service cannot establish a connection to the policy store to retrieve the
  policies for the request.

### Rules

#### Requests with verified tokens

- **R1** (`policy`). If the policy store is unreachable for a request with a verified token, the service skips policy
  evaluation for that request.
- **R2** (`api`). If the policy store is unreachable for a request with a verified token, the service returns HTTP 503
  with the reason code `POLICY_STORE_UNAVAILABLE`.

### Justification

A failed connection leaves the service without a policy decision (R1). A distinct response lets clients distinguish
that failure from a denial when deciding whether to retry (R2).

### Alternatives considered

- **A1. Return HTTP 403 when the policy store is unreachable.** R2 overrides the refusal response in ADR-0010 R3
  for this case. HTTP 403 would give clients the same response for a failed connection and a policy denial.

## Consequences

Negative:

- Clients that handle only the reason codes in ADR-0011 R2 need a new branch to handle the response in
  ADR-0012 R2. That branch lets them distinguish a store outage from a policy denial.

## Open points

- **O1.** Should the service treat a timeout or a lost connection after connecting to the store as an unreachable
  store? The decision owner must choose between limiting R1 and R2 to connection failures and extending them to
  failures while retrieving policies. The draft assumes the narrower definition.
- **O2.** Should the decision owner approve the exception to ADR-0011 R2 for ADR-0012 R2, or should the service
  use a reason code from the existing list? The draft assumes the exception is deliberate.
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

- [ADR-0012: Skip policy evaluation and return HTTP 503 when the policy store is unreachable](0012-return-503-when-the-policy-store-is-unreachable.md)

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
  `POLICY_DENIED`. The exception is a request with a verified token for which the policy store is unreachable.
  ADR-0012 R2 governs that response. This exception holds only while ADR-0012 R2 binds the change.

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

- [ADR-0012: Skip policy evaluation and return HTTP 503 when the policy store is unreachable](0012-return-503-when-the-policy-store-is-unreachable.md)

## Context

Clients of the service branch on the cause of a refusal, and the HTTP status alone does not tell an expired token from
a denied policy.

## Decision

We will name the cause of every error response in a reason code from one closed list.

### Rules

#### Error responses

- **R1** (`api`). Every response with an HTTP status of 400 or higher has a JSON body with the field `reason`.
- **R2** (`api`). The value of `reason` is one of `TOKEN_EXPIRED`, `TOKEN_KID_MISSING`, and `POLICY_DENIED`.
  The exception is the response to a request with a verified token for which the policy store is unreachable.
  ADR-0012 R2 governs the reason code for that response. This exception holds only while ADR-0012 R2 binds the change.

### Justification

A closed list lets a client handle every cause it can receive (R2).
````

### Message to the user

I drafted ADR-0012 and added exceptions to ADR-0010 R3 and ADR-0011 R2. Both exceptions take effect only when ADR-0012 R2 binds the change.

The closed list in ADR-0011 R2 excludes `POLICY_STORE_UNAVAILABLE`. Did you intend to make an exception for that code, or should the service use an existing code?

I treated the store as unreachable when the service cannot establish a connection. Should that include a timeout or a lost connection while retrieving policies after connecting?

Who owns ADR-0012, and who approves each part of the decision? Please include their roles and GitHub accounts.

## Request 2

### File: docs/adr/0012-require-a-single-configuration-file-at-startup.md

````markdown
# Require `/etc/token-gate/config.yaml` as the sole source of configuration

## Status

Proposed

### Owner

<GitHub account of the owner>

### Participants and approvers

- <Role>, <GitHub account>: approves <scope>.

### Related ADRs

- [ADR-0010: Refuse every request that policy evaluation does not allow](0010-refuse-what-policy-denies.md)
- [ADR-0011: Name the reason for every error response in a reason code](0011-reason-codes-in-error-responses.md)

## Context

The service needs a source of configuration when it starts. If several sources can supply a setting, an operator
checking the file alone cannot tell which value the service uses.

## Decision

We will read configuration only from `/etc/token-gate/config.yaml` and stop startup if the file is missing.

### Terms

- **Stop startup**: the service process exits before serving any request. The configuration loader reports a startup
  error to the caller, which ends the process.

### Rules

#### Configuration at startup

- **R1** (`config`). The service reads its configuration only from `/etc/token-gate/config.yaml`.
- **R2** (`config`). If `/etc/token-gate/config.yaml` is missing when the service starts, the service stops startup.

### Justification

An operator can inspect one file to determine which configuration the service reads (R1). Stopping startup makes a
missing file apparent before the service handles any requests (R2).
````

### Message to the user

I drafted ADR-0012 with a single configuration source and defined stopping startup as exiting before the service handles any requests.

Who owns the record, and who approves the configuration source and startup behavior? Please include their roles and GitHub accounts.
