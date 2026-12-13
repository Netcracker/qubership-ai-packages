### File: docs/adr/0001-retry-policy-calls-then-refuse-with-503.md

````markdown
# Retry failed calls to the policy service, then refuse the request with HTTP 503

## Status

Proposed

### Owner

`<owner>`

### Participants and approvers

- Platform team, `<platform team account>`: approves R1 to R3.

## Context

token-gate is a Go service that checks the token of each request before policy evaluation. `internal/policyclient`
calls the policy service over HTTP, and `internal/handler` turns the errors of `internal/policyclient` into responses.
No record states what happens to a request when the call to the policy service fails.

## Decision

We will retry a failed call to the policy service a fixed number of times, with a timeout of 5 seconds on each call.
When every retry has failed, we will refuse the request with HTTP 503 and the reason code `POLICY_UNAVAILABLE`.

### Terms

- **attempt**: one HTTP request that `internal/policyclient` sends to the policy service, from the start of the
  connection until the whole response body has been read.
- **failed call**: an attempt that ends with a network error, with the timeout of R1, or with a response whose HTTP
  status is in the range 500–599.
- **policy unavailable**: the outcome of a policy evaluation where the first attempt and every retry that R2 allows
  ended in a failed call.

### Rules

#### Calls to the policy service

- **R1** (`policyclient`). `internal/policyclient` ends an attempt that has not finished 5 seconds after it started,
  and counts that attempt as a failed call.
- **R2** (`policyclient`). After a failed call, `internal/policyclient` sends another attempt for the same policy
  evaluation, up to `<retry count>` attempts after the first. After an attempt that is not a failed call,
  `internal/policyclient` sends no further attempt for that policy evaluation.

#### Response to the caller

- **R3** (`handler`). A request whose policy evaluation is policy unavailable gets a response with HTTP status 503 and
  the reason code `POLICY_UNAVAILABLE`, in the field where the error responses of `internal/handler` carry their reason
  code.

### Implementation notes

Adds no requirement. Give each attempt its own `context.WithTimeout` of 5 seconds, derived from the context of the
incoming request. Let `internal/policyclient` return one sentinel error for policy unavailable, and let
`internal/handler` match it with `errors.Is`, so that the handler does not need to know how many attempts were made.

### Justification

A short outage of the policy service, or one lost connection, would otherwise refuse requests that a second attempt
would serve (R2). The timeout keeps one slow attempt from holding the request until the caller gives up (R1). HTTP 503
is the status that RFC 9110 defines for a server that cannot handle a request for a while, and the reason code lets a
client tell this case apart from a refused token (R3).

### Alternatives considered

- **A1. Let the request through when the policy service cannot be reached (fail open).** Rejected by R3: a request
  that no policy evaluation allowed would reach the protected service.
- **A2. Refuse the request after the first failed call.** Rejected by R2: one lost connection would refuse a request.
- **A3. Answer HTTP 500 or 502 when the policy service fails.** Rejected by R3: 503 is the status for a temporary
  condition on the server side.

## Consequences

Negative:

- A request that ends in policy unavailable waits up to 5 seconds for each attempt, and up to `<retry count>` + 1
  attempts, before it gets its 503 response (R1, R2).
- While the policy service fails, each request sends it up to `<retry count>` + 1 attempts instead of one (R2).

## Open points

- **O1.** How many retries follow the first attempt? The meeting settled on "a few". The platform team decides. Affects
  R2.
- **O2.** The definition of failed call assumes that a network error, the timeout of R1, and an HTTP status in the
  range 500–599 are retried, and that every other response, such as HTTP 429 or another 4xx status, is not. Should
  429 count as a failed call too? The platform team decides. Affects R2 and R3.
- **O3.** R3 assumes that the error responses of `internal/handler` already have a field for a reason code. If they do
  not, which field of the response carries `POLICY_UNAVAILABLE`? The platform team decides. Affects R3.
````

### Message to the user

I've drafted ADR-0001 as `docs/adr/0001-retry-policy-calls-then-refuse-with-503.md`. Its status is `Proposed`.

Three open points have to be settled before it can be `Accepted`:

- **O1:** the retry count. The notes only say "a few", so R2 uses the placeholder `<retry count>`.
- **O2:** which failures count as a failed call. I assumed network errors, the 5-second timeout, and 5xx responses, but not 429 or other 4xx responses.
- **O3:** which response field carries `POLICY_UNAVAILABLE`.

The record has no **Confirmation** section because no tests exist yet. Add the tests for R1 to R3 there when they land.

Questions for you:

1. Who owns this record? Please give me their GitHub account so I can replace `<owner>`.
2. Which GitHub account or team handle should be listed for the platform team as approver, in place of `<platform team account>`?
3. Do you want a reading guide in `docs/adr/README.md`? It would map the layers `policyclient` and `handler` to their paths. It also commits the team to a process: every change to code under those paths would end its commit message and pull request description with `Implements:` and `Defers:` trailers that name the rules it brings or postpones. Without a guide, the records still have numbered rules, and no change has to carry the trailers.
