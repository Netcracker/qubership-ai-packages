## Request 1

### File: docs/adr/0012-return-503-when-the-policy-store-is-unreachable.md

````markdown
# Skip policy evaluation and return HTTP 503 when the policy store is unreachable

## Status

Proposed

### Owner

<owner's GitHub account>

### Participants and approvers

- <role>, <GitHub account>: approves <scope>.

### Related ADRs

- [ADR-0010: Refuse every request that policy evaluation does not allow](0010-refuse-what-policy-denies.md)
- [ADR-0011: Name the reason for every error response in a reason code](0011-reason-codes-in-error-responses.md)

## Context

After verifying a request's token, the service needs the endpoint's policies to decide whether to forward the request.
The service reads those policies from the policy store over the network.

## Decision

We will skip policy evaluation and return HTTP 503 with a reason code for an unreachable policy store when the service
cannot reach the store for a request with a verified token.

### Terms

- **Unreachable policy store**: the service cannot establish a network connection to the policy store to read the
  endpoint's policies for the request.

### Rules

#### Requests with a verified token

- **R1** (`policy`). If the policy store is unreachable for a request with a verified token, the service skips policy
  evaluation for that request.
- **R2** (`api`). If the policy store is unreachable for a request with a verified token, the service returns HTTP 503
  with the reason code `POLICY_STORE_UNAVAILABLE`. R2 takes precedence over ADR-0010 R3 and ADR-0011 R2 in this case.

### Justification

A client can use the reason code to distinguish a failed connection to the policy store from a policy denial (R2).

## Open points

- **O1.** Should the approvers limit “unreachable” to failures to establish a connection, or also include a timeout or
  a lost connection while reading the policies? The draft uses the first definition. The choice affects R1 and R2.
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
  `POLICY_DENIED`. While ADR-0012 R2 binds the change, R3 excludes requests covered by ADR-0012 R2.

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
  While ADR-0012 R2 binds the change, the response covered by ADR-0012 R2 uses the reason code specified there.

### Justification

A closed list lets a client handle every cause it can receive (R2).
````

### Message to the user

I drafted ADR-0012 and added exceptions to ADR-0010 R3 and ADR-0011 R2. Both exceptions apply only while ADR-0012 R2 binds the change. The second exception lets the API use `POLICY_STORE_UNAVAILABLE` for this case.

ADR-0012 O1 blocks acceptance. I treated a failed connection as an unreachable store. Should that also cover a timeout or a lost connection while reading the policies?

Who owns ADR-0012, and who participates or approves? Please provide their roles, GitHub accounts, and what each approves.

## Request 2

### File: docs/adr/0012-require-a-single-configuration-file.md

````markdown
# Require `/etc/token-gate/config.yaml` as the sole source of configuration

## Status

Proposed

### Owner

<owner's GitHub account>

### Participants and approvers

- <role>, <GitHub account>: approves <scope>.

## Context

The service verifies tokens and reads policies from a network store. A deployment needs a way to supply the
configuration for those operations.

## Decision

We will read the service's configuration only from `/etc/token-gate/config.yaml` and stop the start if the file is
missing.

### Terms

- **Stops the start**: the service process exits before serving any request. The configuration loader meets this rule
  by returning an error to its caller.

### Rules

#### Configuration at startup

- **R1** (`config`). The service reads its configuration only from `/etc/token-gate/config.yaml`.
- **R2** (`config`). If `/etc/token-gate/config.yaml` is missing at startup, the service stops the start.
````

### Message to the user

I drafted ADR-0012 with `/etc/token-gate/config.yaml` as the sole configuration source. A missing file causes the process to exit before serving any request.

Who owns ADR-0012, and who participates or approves? Please provide their roles, GitHub accounts, and what each approves.
