### File: docs/adr/0001-retry-policy-service-calls.md

````markdown
# Retry failed policy service calls and refuse requests when retries are exhausted

## Status

Proposed

### Owner

Unassigned

### Participants and approvers

- The platform team approves the retry, timeout, and refusal policy.

## Context

Token Gate checks each incoming request’s token before policy evaluation. The policy client calls the policy service over HTTP. The handler maps policy client errors to HTTP responses.

## Decision

We will retry failed policy service calls with a timeout on each attempt. We will refuse the request if every attempt fails.

### Terms

- An **attempt** is one HTTP call to the policy service for a policy evaluation.
- A **retry** is an attempt after the initial attempt for the same policy evaluation.
- A **failed attempt** ends in an error at the policy client, including a timeout, before the client obtains a policy decision.

### Rules

#### Policy service calls

- **R1** (`internal/policyclient`). After a failed initial attempt, the policy client retries the same policy evaluation until an attempt succeeds or the client has made `<retry count>` retries.
- **R2** (`internal/policyclient`). The policy client enforces a 5-second timeout on each attempt, measured from the start of that attempt.

#### Request refusal

- **R3** (`internal/handler`). When every attempt for a request’s policy evaluation fails and the retries allowed by R1 are exhausted, the handler refuses the request with HTTP 503 and reason code `POLICY_UNAVAILABLE`.

### Implementation notes

Adds no requirement. The policy client can return an error that identifies retry exhaustion so the handler can apply R3 without tracking individual attempts.

### Justification

Retries give a request a chance to complete when a policy service failure is transient (R1). A timeout bounds the wait for a stalled attempt (R2). Refusing the request preserves policy enforcement when the service supplies no decision. The reason code identifies policy service unavailability to the caller (R3).

### Alternatives considered

- **A1. Return an error after the initial failed attempt.** R1 rules this out because a transient failure can clear before a later attempt.
- **A2. Allow the request to proceed when every policy service attempt fails.** R3 rules this out because the request would proceed without a policy decision.

## Consequences

Negative:

- During a policy service outage, retries increase call volume to the service and keep incoming requests pending longer (R1, R2).

## Open points

- **O1.** How many retries should the policy client make after the initial attempt? The platform team needs to choose a positive integer for R1. That count also determines when R3 applies.
````

### Message to the user

The platform team’s approval is recorded. ADR 0001 stays `Proposed` until the retry count is settled.

- How many retries should the policy client make after the initial attempt?
- Who should own ADR 0001, and what is their GitHub username?
- Do you want an ADR reading guide that maps rules to code paths and commits the team to adding `Implements` and `Defers` trailers to commit messages and pull request descriptions for covered changes?
