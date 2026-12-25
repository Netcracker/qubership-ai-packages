### File: docs/adr/0001-handle-policy-service-failures.md

````markdown
# Retry failed policy service calls and refuse requests when retries fail

## Status

Proposed

## Context

The service checks each request's token before policy evaluation. `internal/policyclient` calls the policy service over HTTP, and `internal/handler` turns client errors into responses.

## Decision

We will retry failed calls to the policy service and refuse the request when the retries fail.

### Rules

#### Policy service calls

- **R1** (`internal/policyclient`). When a policy service call fails, the policy client retries it up to `<retry count>` times.
- **R2** (`internal/policyclient`). The policy client times out each policy service call after 5 seconds.

#### Request responses

- **R3** (`internal/policyclient`, `internal/handler`). When the initial policy service call and every retry fail, the service refuses the request with HTTP 503 and reason code `POLICY_UNAVAILABLE`.

## Consequences

Negative:

- Retries can increase request latency while allowing the policy service another chance to respond (R1, R2).

## Open points

- **O1.** How many retries follow the initial call? The platform team decides the value of `<retry count>` in R1.
- **O2.** Which outcomes count as a failed policy service call for R1 and R3? The platform team decides whether failures include timeouts, transport errors, and particular HTTP responses.
- **O3.** Should retries use a delay or backoff, or should the implementation choose? The platform team decides whether R1 needs a timing requirement.
````

### Message to the user

The platform team approved the decision, but ADR-0001 remains Proposed because the retry count, failure conditions, and retry timing are unresolved.

How many retries should follow the initial call? Which timeouts, transport errors, and HTTP responses should count as failures? Should retries use a delay or backoff, or should the implementation choose?

Would you like an ADR reading guide? Unless the team opts out, adding it commits code changes under the mapped paths to include `Implements` and `Defers` trailers in commit messages and pull request descriptions.
