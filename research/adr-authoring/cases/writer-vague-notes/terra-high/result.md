### File: docs/adr/0001-retry-failed-policy-service-calls.md

````markdown
# Retry failed policy service calls before refusing the request

## Status

Proposed

## Context

`example/token-gate` checks each request's token before policy evaluation. The policy client calls the policy service over HTTP, and the handler turns client errors into responses.

The platform team approved the decision, but the meeting notes do not specify the retry count or which failures qualify for retry.

## Decision

We will retry failed policy service calls before refusing the request. Each call has a timeout, and an exhausted retry sequence produces a service-unavailable response.

### Rules

#### Policy service calls

- **R1** (`internal/policyclient`). When a policy service call fails, the policy client retries it up to <retry count> times.
- **R2** (`internal/policyclient`). Each policy service call, including a retry, times out after 5 seconds.

#### Response after retries

- **R3** (`internal/handler`). When the initial policy service call and all its retries fail, the handler refuses the request with HTTP 503 and reason code `POLICY_UNAVAILABLE`.

## Consequences

Negative:

- Retries can increase request latency and load on the policy service, in exchange for an opportunity to recover from a failed call (R1).

## Open points

- **O1.** How many retries should follow the initial call? The platform team decides the value of <retry count> (R1).
- **O2.** Which policy service call failures qualify for retry: all failures, or a defined subset? R1 assumes all failures; the platform team decides the scope (R1, R3).
````

### Message to the user

The platform team approved the decision, but ADR-0001 remains Proposed until the retry count and the failures eligible for retry are settled.

How many retries should follow the initial call, and should every policy service call failure qualify or only a defined subset? Did the team consider refusing the request immediately, or another alternative?

Would you like to add an ADR reading guide? It would commit changes to mapped code paths to include `Implements` and `Defers` trailers in commit messages and pull request descriptions.
