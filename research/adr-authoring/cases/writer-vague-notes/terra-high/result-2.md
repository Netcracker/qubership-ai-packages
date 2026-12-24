### File: docs/adr/0001-retry-policy-service-failures.md

````markdown
# Retry policy service failures before refusing the request

## Status

Proposed

## Context

The service checks each request's token before policy evaluation. `internal/policyclient` calls the policy service over HTTP, and `internal/handler` turns its errors into responses.

## Decision

We will retry failed policy service calls with a timeout on each call. If all attempts fail, we will refuse the request.

### Terms

- **Attempt**: one HTTP call to the policy service, including the initial call and any retry.
- **Failed attempt**: an attempt that ends in an error, including a timeout. O2 asks which errors this includes.

### Rules

#### Policy service calls

- **R1** (`internal/policyclient`). After a failed attempt, the policy client makes another attempt, up to `<retry count>` retries after the initial attempt.
- **R2** (`internal/policyclient`). The policy client times out each attempt after 5 seconds.

#### Request response

- **R3** (`internal/handler`). When the initial attempt and every retry have failed, the handler refuses the request with HTTP 503 and reason code `POLICY_UNAVAILABLE`.

## Consequences

Negative:

- Retries can increase request latency before a request is refused. They give a subsequent attempt an opportunity to succeed (R1, R3).

## Open points

- **O1.** How many retries should follow the initial attempt? The meeting notes say "a few" without a number. The platform team decides the value for R1.
- **O2.** Which errors count as failed attempts for R1 and R3? The draft assumes all errors, including timeouts; the platform team should decide whether to retry all errors or a specified subset.
````

### Message to the user

The platform team approved the decision, but ADR-0001 remains Proposed until the retry count and the errors eligible for retry are settled.

How many retries should follow the initial attempt? Should all policy service errors be retried, or only a specified subset? Were any alternatives considered that should be recorded?

Would you like an ADR reading guide? It would commit changes to code under its mapped paths to include `Implements` and `Defers` trailers in commit messages and pull request descriptions.
