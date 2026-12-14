### File: docs/adr/0001-retry-failed-policy-service-calls-then-refuse-with-503.md

````markdown
# Retry a failed call to the policy service, then refuse the request with HTTP 503

## Status

Proposed

### Owner

`<owner>`

### Participants and approvers

- Platform team, `<platform team account>`: approves R1 to R3.

## Context

token-gate is a Go service that checks the token of each request before policy evaluation. `internal/policyclient`
calls the policy service over HTTP, and `internal/handler` turns the errors of `internal/policyclient` into responses.

A call to the policy service can fail because the service is slow, unreachable, or returns an error. Before this record,
no record decided how often token-gate tries a failed call again, how long it waits for one attempt, or what response a
client gets once the policy service cannot be reached.

## Decision

We will retry a failed call to the policy service a fixed number of times, end each attempt after 5 seconds, and refuse
the request with HTTP 503 and the reason code `POLICY_UNAVAILABLE` when every attempt has failed.

### Terms

- **policy service**: the service that `internal/policyclient` calls over HTTP for policy evaluation.
- **attempt**: one HTTP request that `internal/policyclient` sends to the policy service. An attempt starts when
  `internal/policyclient` starts the request, and it ends when `internal/policyclient` has read the whole response or
  the request fails.
- **call**: the first attempt that token-gate makes for one incoming request, together with every retry of it.
- **failed attempt**: an attempt that R1 ends, an attempt that ends in a transport error such as a refused connection, a
  reset connection, or a failed DNS lookup, or an attempt that receives a response with an HTTP status from 500 to 599.
  An attempt that receives a response with any other status is not a failed attempt.
- **refuse**: token-gate sends the response to the incoming request itself, and the request goes no further than
  token-gate.

### Rules

#### Attempts

- **R1** (`policyclient`). `internal/policyclient` ends an attempt as failed when it has not read the whole response
  within 5 seconds of the start of that attempt.
- **R2** (`policyclient`). After a failed attempt, `internal/policyclient` starts another attempt of the same call only
  while the call has had fewer than `<retry count>` retries. After an attempt that is not a failed attempt,
  `internal/policyclient` starts no further attempt of that call.

#### Response when the policy service is unavailable

- **R3** (`handler`). When every attempt of a call has been a failed attempt, token-gate refuses the incoming request
  with HTTP status 503 and the reason code `POLICY_UNAVAILABLE`.

### Implementation notes

Adds no requirement. Give each attempt its own `context.WithTimeout` of 5 seconds, derived from the context of the
incoming request, so that a client that disconnects also stops the retries. Let `internal/policyclient` return an error
that `internal/handler` can match with `errors.Is` once the last attempt has failed, and map that error to the response
of R3. Test R1 and R2 with an `httptest.Server` that holds a response open longer than 5 seconds, closes the connection,
or returns a status from 500 to 599, and count the attempts it receives.

### Justification

A failure of the policy service is often short, such as a restart or a dropped connection, so a retry turns many of
these failures into a normal answer (R2). A limit on each attempt keeps one hung connection from holding a request
open with no end, and bounds how long a client waits before the next attempt starts (R1).

token-gate cannot know whether a request is allowed without policy evaluation, so it refuses the request rather than
letting it through (R3). Status 503 tells the client that the failure is on the server side and temporary, so the client
can try again later. The reason code lets a client and a dashboard tell this case apart from other 503 responses (R3).

### Alternatives considered

- **A1. Let the request through when the policy service cannot be reached (fail open).** Rejected by R3: a request
  that no policy evaluated would reach the service behind token-gate.
- **A2. Refuse the request with HTTP 403.** Rejected by R3: a client reads 403 as a policy decision and does not try
  again, although the policy never ran.
- **A3. Refuse the request after the first failed attempt.** Rejected by R2: a short failure of the policy service would
  turn into a refused request.

## Consequences

Negative:

- A client waits up to (1 + `<retry count>`) × 5 seconds, plus any delay between attempts, before token-gate refuses its
  request under R3. A client whose own timeout is shorter sees that timeout instead of the 503 response.
- While the policy service is overloaded, the retries of R2 add to its load.

## Open points

- **O1.** How many retries a call gets after its first attempt. The meeting notes say "a few times" and name no number.
  The platform team decides. Affects R2, and the wait named under **Negative**.
- **O2.** Which outcomes count as a failed attempt. This record assumes a timeout under R1, a transport error, or a
  status from 500 to 599, and does not retry any other status. Other answers under consideration: also retry status 429,
  or retry every status other than 2xx. The platform team decides. Affects the term **failed attempt**, R2, and R3.
- **O3.** Where the response of R3 carries the reason code. This record assumes the place token-gate already uses for
  the reason codes of its other refusals. If token-gate has no such place, the answers under consideration are a field
  of a JSON body and a response header. The platform team decides. Affects R3.
````

### Message to the user

I've drafted `docs/adr/0001-retry-failed-policy-service-calls-then-refuse-with-503.md` as the repository's first decision record. Its status is `Proposed`. It has three rules:

- **R1:** each attempt times out after 5 seconds.
- **R2:** a failed attempt is retried up to a fixed number of times.
- **R3:** once every attempt has failed, the request is refused with HTTP 503 and `POLICY_UNAVAILABLE`.

Three open points block acceptance, even though the platform team approves the decision:

- **O1:** the retry count. "A few times" isn't a number, so R2 has the placeholder `<retry count>`.
- **O2:** which failures are retried. I assumed timeouts, transport errors, and 5xx responses, with no retry on 4xx.
- **O3:** where the reason code goes in the response.

Questions for you:

1. **Owner:** who owns this record? The Owner field says `<owner>` for now.
2. **Platform team account:** which GitHub account or team handle should replace `<platform team account>`?
3. **Delay between retries:** was a backoff or a fixed delay agreed? The record doesn't set one, so whoever writes the code picks it. If the team decided one, I'll add it as a rule.
4. **Reading guide:** should I add one in `docs/adr/README.md`, plus a paragraph in the agent instructions? Without it, records still have numbered rules, but changes aren't checked against them. With it, the team commits to ending every commit message and pull request description that changes `internal/policyclient` or `internal/handler` with `Implements:` and `Defers:` trailers. Those trailers name the rules the change brings and the rules it leaves for later.
