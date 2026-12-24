### File: docs/adr/0001-retry-failed-policy-service-calls-then-refuse-with-503.md

````markdown
# Retry a failed policy service call, then refuse the request with HTTP 503

## Status

Proposed

## Context

The service checks the token of each request before policy evaluation. It calls the policy service over HTTP from
`internal/policyclient`, and `internal/handler` turns the errors of that package into responses. A call to the policy
service can fail, so the service needs a limit on how long it waits and an answer for the request when no call succeeds.

## Decision

We will time out each call to the policy service, retry a failed call a limited number of times, and refuse the request
with HTTP 503 when every retry has failed.

### Terms

- **call**: one HTTP request to the policy service. The first attempt and each retry are separate calls.
- **failed call**: a call that ends in a timeout, a transport error such as a refused connection, or an HTTP 5xx
  response.

### Rules

#### Calls to the policy service

- **R1** (`internal/policyclient`). Each call to the policy service times out 5 seconds after it starts.
- **R2** (`internal/policyclient`). When a call to the policy service is a failed call, the policy client retries it, up
  to `<retry count>` retries after the first call. It stops retrying at the first call that is not a failed call.

#### Response to the request

- **R3** (`internal/handler`). When the first call to the policy service and every retry are failed calls, the handler
  refuses the request with HTTP 503 and the reason code `POLICY_UNAVAILABLE`.

### Implementation notes

Adds no requirement. Give each call its own deadline, for example with `context.WithTimeout`, so that a slow first call
does not use up the time of the retries. Return a distinct error from `internal/policyclient` when every retry has
failed, so that `internal/handler` can map it to the response.

## Consequences

Negative:

- A request can wait for 5 seconds times (`<retry count>` + 1), plus any delay between retries, before it is refused
  (R1, R2, R3).
- Retries send more calls to a policy service that is already failing or overloaded (R2).

## Open points

- **O1.** How many retries follow the first call? The meeting notes say "a few times". The platform team decides. It
  affects R2 and R3.
- **O2.** Which outcomes make a call a failed call? This record assumes a timeout, a transport error, or an HTTP 5xx
  response. The platform team decides whether other outcomes, such as HTTP 429 or a response body that cannot be parsed,
  count too. It affects R2 and R3.
````

### Message to the user

I wrote the record as `Proposed`, although the notes say the platform team approves the decision. It can move to `Accepted`, with the acceptance date, once these two open points are settled:

1. **Retry count (O1):** how many retries follow the first call? The notes say only "a few times", so the record has the placeholder `<retry count>`.
2. **Failed call (O2):** is it right that timeouts, transport errors, and HTTP 5xx responses count as failures? The notes don't define this, so it is my assumption. What should happen on HTTP 429 or an unreadable response body?

Two more questions don't block the record as written:

- **Delay and total time:** did the team decide on a delay or backoff between retries, or an overall deadline for the request? The record requires neither. If your callers time out sooner than the worst-case wait, they never receive the 503.
- **Alternatives:** did the meeting weigh any other options, such as allowing the request when the policy service is down, or not retrying at all? The notes mention none and give no reason for the choice, so the record has no "Alternatives considered" or "Justification" section.
