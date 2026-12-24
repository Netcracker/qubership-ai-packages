### File: docs/adr/0001-retry-failed-policy-service-calls.md

````markdown
# Retry failed policy service calls and refuse the request if every retry fails

## Status

Proposed

## Context

`token-gate` checks each request's token before policy evaluation. The policy client calls the policy service over HTTP.
The handler converts policy client errors into HTTP responses.

## Decision

We will retry failed calls to the policy service, limit the wait for each call, and refuse the request if the retries
fail.

### Terms

- **Retry** means a call to the policy service after a failed call for the same policy evaluation. The initial call
  does not count as a retry.
- **Failed call** means a call that ends in a transport error, times out, or receives an HTTP 5xx response.

### Rules

#### Calls to the policy service

- **R1** (`internal/policyclient`). The policy client applies a 5-second timeout to each call to the policy service,
  including the initial call and each retry.
- **R2** (`internal/policyclient`). After a failed call, the policy client retries until a call succeeds or
  `<retry count>` retries have failed for the same policy evaluation.

#### Request refusal

- **R3** (`internal/handler`). If the initial call to the policy service and all `<retry count>` retries fail,
  the handler refuses the request with HTTP 503 and reason code `POLICY_UNAVAILABLE`.

## Consequences

Negative:

- During a sustained outage, retries add traffic to the policy service and delay the response to the caller.
  Each retry gives the service another chance to complete the evaluation if the failure was temporary (R1, R2).

## Open points

- **O1.** How many retries does the platform team require after the initial call? The meeting notes specify
  “a few” retries. The count determines when the policy client stops retrying and the handler refuses the request
  (R2, R3).
- **O2.** Does the platform team count transport errors, timeouts, and HTTP 5xx responses as failed calls, or
  should only transport errors and timeouts count? The draft assumes all three count (R2, R3).
````

### Message to the user

The platform team approved the decision. ADR-0001 remains `Proposed` pending two answers.

- How many retries should follow the initial call? The notes say “a few.” (ADR-0001 O1)
- Should HTTP 5xx responses trigger retries alongside transport errors and timeouts, as the draft assumes, or should retries cover only transport errors and timeouts? (ADR-0001 O2)

Would you like a reading guide in `docs/adr/README.md`? Adding it would require every change to code under the paths it maps to end both its commit message and its pull request description with `Implements` and `Defers` trailers identifying the rules the change implements or defers.
