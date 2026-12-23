### File: docs/adr/0001-retry-policy-service-calls.md

````markdown
# Retry failed policy service calls and refuse requests when retries fail

## Status

Proposed

## Context

`example/token-gate` checks each request's token before policy evaluation. `internal/policyclient` calls the policy service over HTTP, and `internal/handler` converts its errors into responses.

The platform team approved the policy service failure decision.

## Decision

We will retry failed policy service calls with a timeout on each call. If the retries fail, we will refuse the request.

### Rules

#### Policy service calls

- **R1** (`internal/policyclient`). When a policy service call fails, the policy client retries the call up to `<retry count>` times.
- **R2** (`internal/policyclient`). The policy client times out each policy service call after 5 seconds.

#### Request responses

- **R3** (`internal/handler`). When the initial policy service call and every retry for a request fail, the handler refuses the request with HTTP 503 and reason code `POLICY_UNAVAILABLE`.

### Implementation notes

Adds no requirement. The policy client can return an error after exhausting retries, and the handler can map that error to the response in R3.

### Justification

Retries can recover from a temporary policy service failure (R1). The timeout bounds the duration of each call (R2). Refusing the request after failed retries avoids proceeding without a policy evaluation and gives the caller a reason code (R3).

### Alternatives considered

The meeting notes do not record alternatives.

## Consequences

Negative:

- Retries can increase request latency and policy service load during a failure (R1). They also give a temporary failure time to clear.

## Open points

- **O1.** How many retries should follow the initial call? The platform team must choose the retry count; the notes say only "a few times" (R1, R3).
- **O2.** Which policy service call failures should trigger retries: all failures, as R1 assumes, or a defined subset? The platform team must decide (R1, R3).
````

### Message to the user

The record remains proposed until the platform team resolves the retry count and the failures that trigger retries.

Would you also like a reading guide for the records? Adding one would commit changes to mapped code paths to include `Implements` and `Defers` trailers in commit messages and pull request descriptions.
