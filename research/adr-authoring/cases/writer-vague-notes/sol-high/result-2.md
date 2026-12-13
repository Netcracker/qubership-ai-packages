### File: docs/adr/0001-handle-policy-service-failures.md

````markdown
# Retry failed policy service calls with a timeout and refuse requests when retries are exhausted

## Status

Proposed

### Owner

`<owner GitHub account>`

### Participants and approvers

- The platform team approves the policy service failure handling.

## Context

Token Gate checks each request's token before policy evaluation. The policy client calls the policy service over HTTP, and the handler translates policy client errors into HTTP responses.

## Decision

We will retry failed policy service calls with a timeout for each attempt. We will refuse the incoming request when the policy client exhausts its retries.

### Terms

- **Attempt** means one HTTP call to the policy service for an incoming request's policy evaluation.
- **Retry** means an attempt after the initial attempt for the same policy evaluation.
- **Failed attempt** means an attempt that ends without a policy evaluation result. A policy denial is a policy evaluation result.

### Rules

#### Policy service calls

- **R1** (`internal/policyclient`). After a failed initial attempt, the policy client retries the same policy evaluation until an attempt returns a result or `<retry count>` retries have failed.
- **R2** (`internal/policyclient`). The policy client applies a timeout of 5 seconds to each attempt, including the initial attempt and every retry.

#### Request refusal

- **R3** (`internal/handler`). When the initial attempt and all retries allowed by R1 fail, the handler refuses the incoming request with HTTP 503 and the reason code `POLICY_UNAVAILABLE`.

### Implementation notes

Adds no requirement. The policy client can return a distinct error when retries are exhausted so the handler can recognize the condition in R3.

### Justification

Retries let an incoming request complete policy evaluation after a transient failure (R1). A timeout limits how long an unresponsive service can delay the next retry or the final refusal (R2). Refusing the request when retries are exhausted preserves policy evaluation as a condition for allowing the request (R3).

### Alternatives considered

- **A1. Return the policy client error after the first failed attempt.** R1 rejects this option because a transient failure would end policy evaluation for the request.
- **A2. Use one shared timeout as the sole deadline for all attempts.** R2 rejects this option because time spent on earlier attempts would reduce the time available to later attempts.

## Consequences

#### Positive

- Callers can distinguish policy service unavailability from a policy denial by the response reason code (R3).

#### Negative

- During a sustained outage, retries add traffic to the policy service and extend the time callers wait for a refusal (R1, R2, R3).

## Open points

- **O1.** How many retries should follow the initial attempt? The platform team decides the limit. It determines when the policy client stops retrying (R1) and when the handler refuses the request (R3).
````

### Message to the user

The platform team approved the design. ADR 0001 stays **Proposed** until the retry count is settled.

- How many retries should the policy client make after the initial attempt?
- Which GitHub account should own the ADR?
- Do you want a reading guide that requires `Implements` and `Defers` trailers in commit messages and pull request descriptions for changes that implement or defer ADR rules in the code it covers?
