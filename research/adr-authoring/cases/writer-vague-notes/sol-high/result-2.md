### File: docs/adr/0001-retry-policy-service-calls.md

````markdown
# Retry failed policy service calls before refusing a request

## Status

Proposed

## Context

Token Gate checks the token of each incoming request before policy evaluation.
The service calls an external policy service over HTTP. Network failures and
policy service outages can prevent it from obtaining a policy evaluation result.

The platform team approved the approach described in this record.

## Decision

We will retry failed policy service calls a limited number of times, apply a
timeout to each attempt, and refuse the request when all attempts fail.

### Terms

- An **attempt** is one HTTP call to the policy service.
- A **retry** is an attempt made after a failed attempt for the same policy evaluation.
- A **failed attempt** is an attempt that ends with an error, including a timeout.
  A policy decision to deny a request is a policy evaluation result.

### Rules

#### Retries and timeouts

- **R1** (`internal/policyclient`). The policy client retries failed attempts
  until it obtains a policy evaluation result or exhausts `<retry count>` retries
  after the initial attempt.
- **R2** (`internal/policyclient`). The policy client applies a timeout of
  5 seconds to each attempt, including the initial attempt and each retry.

#### Request refusal

- **R3** (`internal/handler`). When every attempt for a policy evaluation fails
  and the retry limit in R1 is exhausted, the handler refuses the incoming
  request with HTTP 503 and reason code `POLICY_UNAVAILABLE`.

### Implementation notes

Adds no requirement. The policy client can use a separate Go context with a
5-second timeout for each attempt (R2). A dedicated error type for retry
exhaustion would allow the handler to identify the condition in R3.

### Justification

Retries allow recovery from transient policy service failures (R1).
A timeout bounds the wait for each attempt (R2).
Refusing the request preserves policy enforcement when the service cannot
obtain a policy evaluation result (R3).

### Alternatives considered

The following alternatives and their trade-offs are inferred from the decision.

- **A1. Refuse the request after the first failed attempt.** A transient
  failure would cause an immediate refusal even if the next attempt would
  succeed (R1).
- **A2. Allow the request when all attempts fail.** Requests could proceed
  without a policy evaluation result (R3).

## Consequences

Positive:

- Clients can distinguish policy service unavailability from a policy denial
  using the reason code (R3).

Negative:

- Retries increase request latency and traffic to the policy service during
  outages (R1, R2). This cost buys an opportunity to recover from transient failures.
- Requests with valid tokens can be refused during sustained policy service
  outages to preserve policy enforcement (R3).

## Open points

- **O1.** How many retries should the client make after the initial attempt?
  The platform team must choose the exact count (R1, R3).
- **O2.** Should every policy service call error trigger a retry, or should
  retries apply only to a defined subset of errors? The draft assumes every
  call error qualifies. The platform team must confirm the scope (R1, R3).
````

### Message to the user

The ADR records the platform team's approved approach. Its status remains `Proposed` pending two decisions.

- How many retries should follow the initial attempt?
- Should all policy service call errors trigger retries, or only specific errors?

Would you also like an ADR reading guide and corresponding repository agent instructions? Adopting them commits the team to including `Implements` and `Defers` trailers, as applicable, in commit messages and pull request descriptions for changes to governed code.
