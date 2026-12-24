### File: docs/adr/0001-retry-failed-policy-service-calls-then-refuse-with-503.md

````markdown
# Retry a failed policy service call, then refuse the request with HTTP 503

## Status

Proposed

## Context

`token-gate` checks the token of each request before policy evaluation. `internal/policyclient` calls the policy service
over HTTP, and `internal/handler` turns the errors of `internal/policyclient` into responses. A call to the policy
service can fail, so the service needs a bound on each call and a defined response for a request that gets no policy
decision.

## Decision

We will give each call to the policy service a timeout, retry a failed call a limited number of times, and refuse the
request with HTTP 503 when every call has failed.

### Terms

- **call**: one HTTP request to the policy service. Each retry is a separate call.
- **failed call**: a call that yields no policy decision, for example because of a connection error, the timeout of R1,
  or a response that carries no decision. A call that returns a decision to deny is not a failed call.

### Rules

#### Calls to the policy service

- **R1** (`internal/policyclient`). `internal/policyclient` times out each call to the policy service, retries included,
  after 5 seconds.
- **R2** (`internal/policyclient`). When a call to the policy service fails, `internal/policyclient` retries it until a
  call returns a policy decision or `<retry count>` retries have failed. After the last failed retry,
  `internal/policyclient` returns an error.

#### Response to the caller

- **R3** (`internal/handler`). When the first call to the policy service and every retry of it have failed,
  `internal/handler` refuses the request with HTTP 503 and the reason code `POLICY_UNAVAILABLE`.

### Implementation notes

Adds no requirement. Derive a separate `context.WithTimeout` for each call, so that a retry does not inherit the expired
deadline of the call before it. Returning an error that `internal/handler` can match with `errors.Is` or `errors.As` lets
it tell an unavailable policy service from other errors.

## Consequences

Negative:

- A request can wait for (`<retry count>` + 1) × 5 seconds, plus any delay between calls, before it is refused (R1, R2,
  R3). In return, a later call can still get a decision after an earlier one fails.
- Retries send more calls to a policy service that may already be overloaded (R2).

## Open points

- **O1.** How many retries follow the first failed call? The platform team decides. Affects R2 and R3.
- **O2.** Which outcomes make a call a failed call? This record assumes every outcome without a policy decision,
  including an HTTP 4xx response. The alternative is to retry only connection errors, timeouts, and HTTP 5xx responses,
  and to handle other responses without a retry and outside R3. The platform team decides. Affects R2 and R3.
````

### Message to the user

I drafted ADR-0001 as `Proposed`. The platform team's approval is in the notes, but two open points block `Accepted`:

- **ADR-0001 O1:** How many retries should follow the first failed call? The notes say only "a few", so ADR-0001 R2 has a `<retry count>` placeholder.
- **ADR-0001 O2:** Should every call without a policy decision be retried, including one that gets an HTTP 4xx response? I assumed yes.

Some other questions:

- **Delay and total time:** Should there be a delay or backoff between calls, or an overall deadline for the request? The notes give neither, so the record leaves the delay to the implementer and sets no overall deadline.
- **Reasons and alternatives:** Why retry and then refuse, and did the team weigh other options, such as refusing on the first failure? The notes give none, so the record has no Justification or Alternatives considered section.
- **Reading guide:** Do you want me to add `docs/adr/README.md`, plus a short paragraph in `AGENTS.md` pointing to it, so that changes can be checked against these rules? This commits the team to ending the commit message and pull request description of every change to code under the mapped paths with `Implements:` and `Defers:` trailers, where the change brings or leaves out a rule. I have not added either one.
