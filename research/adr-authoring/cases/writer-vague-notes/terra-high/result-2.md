### File: docs/adr/0001-retry-policy-service-failures.md

````markdown
# Retry policy service failures before refusing the request

## Status

Proposed

### Owner

TBD

### Participants and approvers

- Platform team, account TBD: approves the decision.

## Context

`example/token-gate` checks each request's token before policy evaluation. It calls the policy service over HTTP through `internal/policyclient`; `internal/handler` turns policy client errors into responses.

A policy service call can fail before the service returns a policy evaluation.

## Decision

We will retry failed policy service calls with a timeout for each call. If the retries fail, we will refuse the request.

### Rules

#### Policy service calls

- **R1** (`internal/policyclient`). When a policy service call fails with <failure cases>, the policy client retries the call up to <retry count> times.
- **R2** (`internal/policyclient`). Each policy service call, including a retry, times out after 5 seconds.

#### Refusal

- **R3** (`internal/policyclient`, `internal/handler`). When the initial policy service call and all its retries fail, the service refuses the request with HTTP 503 and reason code `POLICY_UNAVAILABLE`.

### Implementation notes

Adds no requirement. The policy client can report retry exhaustion to the handler as a distinct error so the handler can produce the response in R3.

### Justification

Retries give the policy service another opportunity to complete an evaluation after a failure (R1). A timeout limits the wait for each call (R2). Refusing the request preserves the policy evaluation boundary when no evaluation can be obtained (R3).

### Alternatives considered

The meeting notes do not record alternatives considered.

## Consequences

Negative:

- Retries can increase request latency and add load to the policy service during an outage (R1, R2).
- Requests are refused while the policy service remains unavailable through the retries (R3).

## Open points

- **O1.** How many retries follow the initial failed call? The platform team decides the count. This affects R1 and the exhaustion condition in R3.
- **O2.** Which failures trigger a retry: timeouts and transport errors, HTTP error responses, or another set? The platform team decides the failure cases. This affects R1 and the exhaustion condition in R3.
````

### Message to the user

The platform team approved the decision, but the record remains Proposed until its open points are resolved.

Who will own the ADR, and what are the owner's GitHub account and the platform team's account? How many retries should follow the initial call, and which failures should trigger them?

Should the repository add an ADR reading guide? The guide would commit changes to mapped code paths to include `Implements` and `Defers` trailers in commit messages and pull request descriptions.
