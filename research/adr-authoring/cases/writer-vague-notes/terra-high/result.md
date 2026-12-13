### File: docs/adr/0001-handle-policy-service-failures.md

````markdown
# Retry failed policy service calls and refuse requests when retries fail

## Status

Proposed

### Owner

TBD

### Participants and approvers

- Platform team: approves the decision.

## Context

The service checks each request's token before policy evaluation. Policy evaluation depends on a policy service
called over HTTP.

## Decision

We will retry failed calls to the policy service, limit the duration of each call, and refuse the request when all
attempts fail.

### Rules

#### Policy service calls

- **R1** (`policyclient`). When a call to the policy service fails, the policy client retries it up to
  `<retry count>` times before giving up.
- **R2** (`policyclient`). Each call to the policy service, including a retry, times out after 5 seconds.

#### Request response

- **R3** (`handler`). When the initial policy service call and every retry fail, the handler refuses the request with
  HTTP 503 and reason code `POLICY_UNAVAILABLE`.

### Justification

Retries can recover from transient policy service failures (R1). A timeout limits how long each call can wait (R2).
Refusing the request keeps the service from proceeding without a policy decision (R3).

### Alternatives considered

The meeting notes do not record alternatives considered.

## Consequences

Negative:

- Retries can increase request latency and add load to an unavailable policy service (R1, R2).
- Requests are refused during a sustained policy service failure (R3).

## Open points

- **O1.** How many retries should follow the initial failed call? The platform team must choose the count; it affects
  R1.
- **O2.** Which policy service failures should trigger a retry? R1 assumes every failure does. The platform team must
  decide whether that includes all HTTP error responses, timeouts, and cancellation; the answer affects R1 and R3.
````

### Message to the user

The platform team approved the decision, but the ADR remains Proposed until the retry count and failure scope are settled.

Who will own the record, and what is their GitHub account? How many retries should follow the initial call? Should retries include all HTTP error responses, timeouts, and cancellation?

Should the repository adopt an ADR reading guide? It would require changes to code under the guide’s mapped paths to end both commit messages and pull request descriptions with `Implements` and `Defers` trailers.
