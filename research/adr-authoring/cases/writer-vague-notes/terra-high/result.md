### File: docs/adr/0001-handle-policy-service-failures.md

````markdown
# Retry failed policy service calls and refuse requests when retries fail

## Status

Proposed

### Owner

TBD

### Participants and approvers

- Platform team, account TBD: approves the decision.

## Context

The token-gate service checks each request's token before policy evaluation. Policy evaluation depends on an HTTP
call to the policy service, which can fail or take too long to respond.

## Decision

We will retry failed policy service calls with a timeout for each call. If the retries fail, we will refuse the
request.

### Terms

- **Retry**: a policy service call made after a failed call for the same request.
- **Failed call**: a policy service call that times out or encounters another failure covered by R1. The other
  failures are subject to O2.

### Rules

#### Policy service calls

- **R1** (`policyclient`). When a policy service call fails, the policy client makes up to `<retry count>` retries
  for the same request, stopping if a retry succeeds.
- **R2** (`policyclient`). Each policy service call, including a retry, times out after 5 seconds.

#### Request response

- **R3** (`handler`). When the initial policy service call and every retry for a request fail, the handler refuses
  the request with HTTP 503 and reason code `POLICY_UNAVAILABLE`.

### Implementation notes

Adds no requirement. `internal/policyclient` can report exhausted retries to `internal/handler`, which can map that
result to the response in R3.

### Justification

Retries can recover from a temporary policy service failure (R1). A timeout bounds the wait for an individual call
(R2). Refusing the request when retries fail avoids proceeding without a policy result (R3).

### Alternatives considered

- **A1. Refuse the request after the first failed policy service call.** Rejected by R1: this gives a temporary
  failure no opportunity to recover.
- **A2. Proceed without a policy result after retries fail.** Rejected by R3: policy evaluation would not have
  produced a result for the request.

## Consequences

Negative:

- Retries can increase request latency and add load to the policy service during an outage.
- Requests can be refused during a policy service outage.

## Open points

- **O1.** How many retries follow the initial failed call? The platform team decides the count. This affects R1 and
  when R3 applies.
- **O2.** Which failures trigger retries: all call failures, or a specified subset such as timeouts, transport
  errors, and selected HTTP responses? R1 assumes all call failures are retried. The platform team decides; this
  affects R1 and R3.
````

### Message to the user

The record remains Proposed because the retry count and the failures that trigger retries are open. Who should own the record, and what is the platform team's GitHub account?

How many retries should follow the initial call? Should retries cover all call failures, or a specified subset?

Should the repository add an ADR reading guide? It would commit changes to mapped code paths to end their commit messages and pull request descriptions with `Implements` and `Defers` trailers.
