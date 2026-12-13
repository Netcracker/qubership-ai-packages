### File: docs/adr/0001-retry-policy-service-calls.md

````markdown
# Retry failed policy service calls and refuse the request if retries fail

## Status

Proposed

### Owner

Unassigned

### Participants and approvers

- The platform team approved retrying failed calls, applying a timeout to each attempt, and refusing requests when retries fail.

## Context

`example/token-gate` checks each incoming request's token before policy evaluation. The policy client calls the policy service over HTTP. A request that passes the token check can still fail to obtain a policy decision if that call fails.

## Decision

We will retry failed policy service calls and apply a timeout to each attempt. If every attempt fails, we will refuse the incoming request with a response that identifies policy service unavailability.

### Terms

- A **policy service attempt** is one outbound HTTP call to the policy service for an incoming request.
- A **retry** is a policy service attempt after the initial attempt for the same incoming request.
- A **failed attempt** is a policy service attempt that ends in a policy client error, including a timeout.

### Rules

#### Policy service calls

- **R1** (`internal/policyclient`). After a failed policy service attempt, the policy client retries the call for the same incoming request until an attempt succeeds or `<retry count>` retries have failed.
- **R2** (`internal/policyclient`). The policy client applies a timeout of 5 seconds to each policy service attempt, including the initial attempt and each retry.

#### Request refusal

- **R3** (`internal/handler`). When the initial policy service attempt and all retries under R1 fail, the handler refuses the incoming request with HTTP 503 and reason code `POLICY_UNAVAILABLE`.

### Justification

Retries let a request proceed if the policy service recovers from a transient failure (R1). A timeout bounds the wait for an individual attempt when the policy service stops responding (R2). The refusal response lets callers identify policy service unavailability (R3).

### Alternatives considered

- **A1. Refuse the request after the first failed policy service attempt.** R1 rules out this approach because a single connection reset could cause the request to fail even if the next attempt would succeed.

## Consequences

### Negative

- During an outage, retries add traffic to the policy service and increase the time callers wait for a refusal (R1, R2, R3).

## Open points

- **O1.** The platform team needs to set the maximum number of retries after the initial attempt. That count determines when the policy client stops retrying (R1) and when the handler refuses the request (R3).
````

### Message to the user

ADR-0001 remains `Proposed` until the platform team confirms the retry count.

- How many retries should the policy client make after the initial attempt?
- Which GitHub account should own the ADR?
- Do you want an ADR reading guide that requires `Implements` and `Defers` trailers in commit messages and pull request descriptions for changes to the code it covers?
