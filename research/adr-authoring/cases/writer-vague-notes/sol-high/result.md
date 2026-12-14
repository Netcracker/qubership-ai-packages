### File: docs/adr/0001-retry-policy-service-calls.md

````markdown
# Retry failed policy service calls and refuse requests if retries fail

## Status

Proposed

### Owner

`<owner GitHub account>`

### Participants and approvers

- The platform team (`<platform team GitHub account>`) approves the decision.

## Context

Token-gate checks each incoming request's token before policy evaluation. It calls the policy service over HTTP to obtain a policy decision. A transient failure can interrupt policy evaluation for a request that passed the token check.

## Decision

We will retry failed policy service calls with a timeout for each attempt. If the retries are exhausted without a policy decision, we will refuse the incoming request.

### Terms

- A **policy service attempt** is one HTTP call to obtain a policy decision for an incoming request.
- A **retry** is a policy service attempt after the initial attempt for the same incoming request.
- A **failed attempt** ends without a policy decision, including when the call times out. A policy denial is a policy decision.

### Rules

#### Policy service calls

- **R1** (`policyclient`). If the initial policy service attempt fails, the policy client retries until an attempt returns a policy decision or it has made `<retry count>` retries for the incoming request.
- **R2** (`policyclient`). The policy client applies a timeout of 5 seconds to each policy service attempt.

#### Response after retry exhaustion

- **R3** (`handler`). When the initial policy service attempt and all retries allowed by R1 fail, the handler refuses the incoming request with HTTP 503 and reason code `POLICY_UNAVAILABLE`.

### Implementation notes

Adds no requirement. A distinct error from `internal/policyclient` after retry exhaustion lets `internal/handler` identify the case covered by R3.

### Justification

Retries let token-gate obtain a policy decision for the same incoming request after a transient failure (R1). The timeout bounds the wait for each attempt if the policy service stops responding (R2). The response lets callers distinguish a policy service failure from a policy denial (R3).

### Alternatives considered

- **A1. Return an error after the first failed attempt.** R1 rejects this because a subsequent attempt can succeed within the same incoming request.
- **A2. Continue processing the request after all policy service attempts fail.** R3 rejects this because continuing would allow the request to proceed without a policy decision.

## Consequences

### Negative

- Retries increase response latency for requests that encounter policy service failures (R1, R2).
- Retries send additional traffic to the policy service during an outage and can slow its recovery (R1).

## Open points

- **O1.** How many retries should follow the initial failed attempt? The platform team decides the count. It sets the limit in R1 and determines when R3 applies.
````

### Message to the user

The platform team approved the approach. ADR 0001 remains `Proposed` until the team sets the retry count.

- How many retries should follow the initial failed attempt?
- Who should own ADR 0001, and which GitHub account identifies the platform team?
- Do you want an ADR reading guide that requires `Implements` and `Defers` trailers in commit messages and pull request descriptions for changes under the paths it covers?
