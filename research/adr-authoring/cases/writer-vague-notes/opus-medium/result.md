### File: docs/adr/0001-retry-failed-policy-service-calls.md

````markdown
# Retry failed calls to the policy service, and refuse the request with HTTP 503 when every retry fails

## Status

Proposed

### Owner

`<owner account>`

### Participants and approvers

- Platform team, `<platform team account>`: approves R1 to R3.

## Context

token-gate checks the token of each request before policy evaluation. Policy evaluation runs in a separate policy
service. `internal/policyclient` calls that service over HTTP, and `internal/handler` turns the errors from
`internal/policyclient` into responses.

A call to the policy service can fail for reasons that pass quickly, such as a dropped connection or a restarting
instance. A second call often succeeds. A call can also hang. Without a time limit, a hanging call holds the incoming
request open for as long as the connection stays up.

## Decision

We will limit each call to the policy service to 5 seconds and retry a failed call a fixed number of times. When the
first call and every retry fail, token-gate refuses the request with HTTP 503 and the reason code `POLICY_UNAVAILABLE`.

### Terms

- **policy call**: one HTTP request from `internal/policyclient` to the policy service, made for one incoming request.
  The first call and each retry are separate policy calls.
- **failed call**: a policy call that times out under R1, ends in a connection error, or receives a response with an
  HTTP status from 500 to 599. A response that denies the request is not a failed call.
- **retry**: a policy call that repeats a failed call for the same incoming request.
- **refuses the request**: token-gate answers the incoming request itself and does not pass it on for further
  processing.

### Rules

#### Calls to the policy service

- **R1** (`policyclient`). `internal/policyclient` ends each policy call that has not received a complete response
  5 seconds after it started, and treats that policy call as a failed call.
- **R2** (`policyclient`). After a failed call, `internal/policyclient` makes a retry, up to `<retry count>` retries
  for one incoming request. `internal/policyclient` makes no retry after a policy call that is not a failed call.

#### Response when the policy service is unavailable

- **R3** (`policyclient`, `handler`). When the first policy call for an incoming request and every retry allowed by R2
  are failed calls, token-gate refuses the request with HTTP status 503 and the reason code `POLICY_UNAVAILABLE`.

### Implementation notes

Adds no requirement. Give each policy call its own `context.WithTimeout` of 5 seconds, so that a retry gets the full
5 seconds rather than what is left of the first call's deadline. Have `internal/policyclient` return one sentinel error,
such as `ErrPolicyUnavailable`, once its retries are used up, and have `internal/handler` map that error with
`errors.Is` to the response that R3 requires. A test with an `httptest.Server` that hangs, closes connections, or
answers 503 can cover R1 to R3 without a real policy service.

### Justification

A failure that passes quickly no longer refuses a request that a second call would have let through (R2). A fixed limit
per call bounds how long a hanging policy service holds an incoming request (R1). The retry count bounds the extra load
that retries put on a policy service that is already failing (R2).

HTTP 503 tells the client that the failure is on the server side and temporary, so a client can try again later. The
reason code `POLICY_UNAVAILABLE` lets clients and dashboards tell this failure apart from a refusal by policy or by the
token check (R3).

### Alternatives considered

- **A1. Let the request through when the policy service is unavailable (fail open).** Rejected by R3: a request would
  skip policy evaluation whenever the policy service fails.
- **A2. Refuse the request after the first failed call, with no retry.** Rejected by R2: a failure that passes quickly
  would refuse requests that a second call would have let through.

## Consequences

Positive:

- Clients can retry on HTTP 503 with `POLICY_UNAVAILABLE` and leave other refusals alone.

Negative:

- When the policy service hangs, an incoming request waits up to 5 seconds for each policy call, which is
  5 × (`<retry count>` + 1) seconds in total, plus any delay between retries, before token-gate refuses it (R1, R2).
- Each retry adds a policy call to a policy service that may already be overloaded (R2).

Follow-ups:

- Document HTTP 503 with `POLICY_UNAVAILABLE` for the clients of token-gate.

## Open points

- **O1.** How many retries does `internal/policyclient` make after the first failed call? The meeting said "a few
  times" and gave no number. The platform team decides. Affects R2, and the worst-case wait under **Negative**.
- **O2.** Which outcomes count as a failed call? The record assumes a timeout, a connection error, and a status from 500
  to 599. Other answers under consideration are to add HTTP 429, or to retry only timeouts and connection errors. The
  platform team decides. Affects R2 and R3 through the term **failed call**.
- **O3.** Does `internal/policyclient` wait between retries? The answers under consideration are no delay, a fixed
  delay, and an exponential backoff with jitter. The platform team decides. Until it is settled, no rule constrains the
  delay. Affects R2, and the worst-case wait under **Negative**.
````

### Message to the user

I wrote ADR-0001 as `docs/adr/0001-retry-failed-policy-service-calls.md`. The repository has no records yet, so I used the default location and the full template. Its status is `Proposed`, and three open points block acceptance:

- **O1:** the number of retries. The notes only say "a few times", so R2 has the placeholder `<retry count>`.
- **O2:** which outcomes count as a failed call. I assumed a timeout, a connection error, or an HTTP 5xx response.
- **O3:** whether `internal/policyclient` waits between retries, and if so, how long.

I need answers to these questions:

1. Who owns this record? I need a GitHub account to replace `<owner account>`.
2. Which GitHub account or team handle should stand for the platform team under **Participants and approvers**?
3. The two rejected alternatives aren't in the meeting notes: letting requests through when the policy service is down, and refusing after the first failure with no retry. I added them because they are the obvious other choices. Did the meeting discuss them, or should I remove them?
4. Do you want a reading guide in `docs/adr/README.md`? It would map the layers (`policyclient` → `internal/policyclient`, `handler` → `internal/handler`) and let changes be checked against the rule numbers. Adding it also commits the team to a process: every commit message and pull request description that changes code under those paths must end with `Implements:` and `Defers:` trailers. I didn't add it without your agreement.
