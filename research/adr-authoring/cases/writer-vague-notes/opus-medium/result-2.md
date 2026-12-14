### File: docs/adr/0001-retry-policy-service-calls-then-refuse-with-503.md

````markdown
# Retry failed calls to the policy service, then refuse the request with HTTP 503 and `POLICY_UNAVAILABLE`

## Status

Proposed

### Owner

`<owner account>`

### Participants and approvers

- Platform team, `<platform team account>`: approves R1 to R3.

## Context

token-gate checks the token of each incoming request before policy evaluation. `internal/policyclient` calls the
policy service over HTTP for that evaluation. `internal/handler` turns the errors of `internal/policyclient` into
responses. The policy service can be slow or unreachable for a short time. Without a decision, an incoming request can
wait on the policy service for an unbounded time, and a failure of one call ends the request.

## Decision

We will bound each call to the policy service with a 5-second timeout and retry a failed call a fixed number of times.
When every call for an incoming request has failed, token-gate refuses the request with HTTP 503 and the reason code
`POLICY_UNAVAILABLE`.

### Terms

- **policy call**: one HTTP request that `internal/policyclient` sends to the policy service, from the start of the
  request until the complete response has been received.
- **failed policy call**: a policy call that `internal/policyclient` ends under R1, that ends in a transport error such
  as a refused connection or a reset, or that receives a response with an HTTP status from 500 to 599. A response that
  carries a policy decision, allow or deny, is not a failed policy call.
- **retry**: a policy call for an incoming request after the first policy call for that request.

### Rules

#### Calls to the policy service

- **R1** (`policyclient`). `internal/policyclient` ends a policy call that has not received its complete response 5
  seconds after the call started.
- **R2** (`policyclient`). After a failed policy call, `internal/policyclient` makes a retry, up to `<retry count>`
  retries for one incoming request. After a policy call that is not a failed policy call, `internal/policyclient`
  makes no retry for that incoming request.

#### Refusal

- **R3** (`policyclient`, `handler`). When the first policy call and every retry that R2 allows for an incoming request
  are failed policy calls, token-gate refuses the incoming request with HTTP status 503 and the reason code
  `POLICY_UNAVAILABLE`, and does not pass it on to policy evaluation's caller as allowed.

### Implementation notes

Adds no requirement. Give each policy call its own context with a 5-second deadline, derived from the context of the
incoming request, so that the deadline of R1 applies per call rather than to the whole sequence of retries. Let
`internal/policyclient` return one exported sentinel error once the retries are spent, and let `internal/handler` map it
with `errors.Is` to the response of R3. A test against an `httptest.Server` that delays, drops, or answers with 5xx can
cover R1 to R3 without network access.

### Justification

Most failures of the policy service are short, such as a restarting instance or a dropped connection, and a retry
completes the incoming request without involving the client (R2). A deadline per call keeps one slow call from holding
the incoming request for an unbounded time, and keeps the worst-case wait a known product of the timeout and the retry
count (R1, R2). HTTP 503 tells the client that the refusal is temporary and that a later attempt can succeed, and the
reason code lets the client and the operator tell this refusal apart from other 503 responses (R3). Refusing the request
keeps a request whose policy was never evaluated out of the service behind token-gate (R3).

### Alternatives considered

- **A1. Let the incoming request through when the policy service cannot be reached (fail open).** Rejected by R3: a
  request whose policy was never evaluated would reach the service behind token-gate.
- **A2. Refuse the incoming request after the first failed policy call, with no retry.** Rejected by R2: a short
  failure of the policy service would refuse requests that a retry would have completed.
- **A3. Refuse with HTTP 502 or 504.** Rejected by R3: 503 marks the refusal as temporary, and the platform team chose
  it together with the reason code.

## Consequences

Positive:

- Clients can retry a refusal with reason code `POLICY_UNAVAILABLE` safely, because no policy decision was made for it.

Negative:

- An incoming request can wait up to 5 seconds times (1 + `<retry count>`) before it is refused under R3, plus any
  delay between retries.
- While the policy service is overloaded, the retries of R2 add up to `<retry count>` more calls per incoming request
  to it.

## Open points

- **O1.** How many retries does `internal/policyclient` make for one incoming request? The meeting said "a few" and
  named no number. The platform team decides. Affects R2, R3, and the worst-case wait under **Negative**.
- **O2.** The definition of **failed policy call** assumes that only a timeout, a transport error, and an HTTP status
  from 500 to 599 are failures, so a 4xx response, including 429, gets no retry and no 503. The alternative is to count
  429 as a failed policy call too. The platform team decides. Affects R2 and R3.
- **O3.** Is the delay between retries a decision, such as a fixed backoff with jitter, or the implementer's choice?
  Where the platform team picks a delay, it becomes a rule of this record. Affects R2 and the worst-case wait under
  **Negative**.
````

### Message to the user

I added `docs/adr/0001-retry-policy-service-calls-then-refuse-with-503.md`. It's the repository's first record, so it uses the default location and numbering. Its status is `Proposed`, and it stays that way until the team settles three open points:

- **O1:** the retry count. The notes say "a few", so R2 has the placeholder `<retry count>` instead of a number I made up.
- **O2:** which failures get a retry. I assumed timeouts, transport errors, and 5xx responses do. 4xx responses, including 429, don't.
- **O3:** whether the delay between retries is a team decision or left to whoever implements it.

Questions for you:

1. Who owns this record? Please give their GitHub account for the Owner field, which has a placeholder for now.
2. Which account should represent the platform team under "Participants and approvers"?
3. Should I add a reading guide (`docs/adr/README.md`) that maps the layers `policyclient` and `handler` to their paths? If you say yes, the team is committing to one thing: every change to code under those paths must end its commit message and pull request description with `Implements:` and `Defers:` trailers. Without a guide, the records still have numbered rules, but changes don't owe the trailers.

The record has no Confirmation section yet because no tests exist for R1 to R3. Add the tests to the record as they land.
