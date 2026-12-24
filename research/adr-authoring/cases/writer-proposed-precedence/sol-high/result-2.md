## Request 1

### File: docs/adr/0012-unreachable-policy-store.md

````markdown
# Skip policy evaluation and return HTTP 503 when the policy store is unreachable

## Status

Proposed

### Owner

<GitHub account>

### Participants and approvers

- <Role>, <GitHub account>: approves <scope>.

### Related ADRs

- [ADR-0010: Refuse every request that policy evaluation does not allow](0010-refuse-what-policy-denies.md)
- [ADR-0011: Name the reason for every error response in a reason code](0011-reason-codes-in-error-responses.md)

## Context

After the service verifies a request's token, policy evaluation reads the endpoint's policies from the policy store
over the network. A network failure can prevent the service from obtaining the policies it needs to decide whether
to forward the request.

## Decision

We will skip policy evaluation and return HTTP 503 with a reason code that identifies the unreachable policy store.

### Terms

- **Unreachable policy store**: a policy store from which the service cannot read the endpoint's policies for the
  request because a network error or timeout prevents the read from completing.

### Rules

#### Requests with verified tokens

- **R1** (`policy`). For a request with a verified token, the service skips policy evaluation when the policy store
  is unreachable.
- **R2** (`api`). For a request with a verified token, the service returns HTTP 503 with the reason code
  `POLICY_STORE_UNAVAILABLE` when the policy store is unreachable.

### Justification

The reason code lets clients distinguish a failure to obtain the policies from a denial after policy evaluation
(R1, R2).

## Open points

- **O1.** Should a timeout while reading policies count as an unreachable policy store, as R1 and R2 assume, or
  should only a network error count? The approvers of this record decide.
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

- [ADR-0012: Skip policy evaluation and return HTTP 503 when the policy store is unreachable](0012-unreachable-policy-store.md)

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
  `POLICY_DENIED`. While ADR-0012 R2 binds the change, this rule excludes requests covered by ADR-0012 R2.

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

- [ADR-0012: Skip policy evaluation and return HTTP 503 when the policy store is unreachable](0012-unreachable-policy-store.md)

## Context

Clients of the service branch on the cause of a refusal, and the HTTP status alone does not tell an expired token from
a denied policy.

## Decision

We will name the cause of every error response in a reason code from one closed list.

### Rules

#### Error responses

- **R1** (`api`). Every response with an HTTP status of 400 or higher has a JSON body with the field `reason`.
- **R2** (`api`). The value of `reason` is one of `TOKEN_EXPIRED`, `TOKEN_KID_MISSING`, and `POLICY_DENIED`.
  While ADR-0012 R2 binds the change, the list also includes the reason code that ADR-0012 R2 specifies for the
  requests it covers.

### Justification

A closed list lets a client handle every cause it can receive (R2).
````

### Message to the user

I drafted ADR-0012 and added exceptions to ADR-0010 R3 and ADR-0011 R2. Both exceptions apply only while ADR-0012 R2 binds the change. The repository’s guide gives that effect to accepted records.

ADR-0012 O1 blocks acceptance. I assumed that a timeout while reading policies counts as an unreachable store. Should that include timeouts, or only network errors?

Who owns ADR-0012, and who participates in or approves it? Please give each person’s role, GitHub account, and approval scope.

## Request 2

### File: docs/adr/0012-configuration-file.md

````markdown
# Read configuration only from `/etc/token-gate/config.yaml` and stop the start if it is missing

## Status

Proposed

### Owner

<GitHub account>

### Participants and approvers

- <Role>, <GitHub account>: approves <scope>.

## Context

The service needs a source of configuration at startup. A missing configuration file leaves the service without
values from that source.

## Decision

We will use `/etc/token-gate/config.yaml` as the sole source of configuration and stop the start if the file is
missing.

### Terms

- **Stops the start**: the service process exits before it serves a request. The configuration loader stops the
  start by returning an error to the caller.

### Rules

#### Configuration at startup

- **R1** (`config`). The service reads its configuration only from `/etc/token-gate/config.yaml`. If that file is
  missing, the service stops the start.
````

### Message to the user

I drafted ADR-0012 with one rule covering the configuration source and the missing-file behavior. I interpreted “stops the start” to mean the process exits before serving a request and the configuration loader returns an error.

Who owns ADR-0012, and who participates in or approves it? Please give each person’s role, GitHub account, and approval scope.
