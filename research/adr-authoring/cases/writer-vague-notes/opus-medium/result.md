### File: docs/adr/0001-retry-policy-service-calls-then-refuse-with-503.md

````markdown
# Retry failed calls to the policy service, then refuse the request with HTTP 503

## Status

Proposed

## Context

token-gate checks the token of each request before policy evaluation. To evaluate policy, `internal/policyclient`
calls the policy service over HTTP, and `internal/handler` turns the errors of `internal/policyclient` into responses.

A call to the policy service can fail. For example, the connection can break, the response can be slow, or the policy
service can return an error. Until this record, nothing decided three things: whether token-gate tries the call again,
how long one call may take, or what the client gets when the policy service cannot be reached.

## Decision

We will retry a failed call to the policy service a fixed number of times, end each call after 5 seconds, and refuse
the request with HTTP 503 and the reason code `POLICY_UNAVAILABLE` when every attempt has failed.

### Terms

- **attempt**: one HTTP request that `internal/policyclient` sends to the policy service for one incoming request. The
  first request and every retry each count as one attempt.
- **retry**: an attempt for an incoming request after the first attempt for that request.
- **failed attempt**: an attempt that R2 ends, an attempt that gets no HTTP response because of a connection or
  transport error, or an attempt that gets a response with an HTTP 5xx status. O2 asks whether this is the right set.
- **refuses the request**: token-gate sends an error response to the client, and the request goes no further than
  token-gate.

### Rules

#### Calls to the policy service

- **R1** (`policyclient`). After a failed attempt, `internal/policyclient` makes a retry for the same incoming request,
  until one attempt does not fail or it has made `<retry count>` retries. It makes no retry beyond `<retry count>`, and
  no retry after an attempt that does not fail.
- **R2** (`policyclient`). `internal/policyclient` ends each attempt that has not received a complete response 5
  seconds after the attempt starts.

#### Response when the policy service is unavailable

- **R3** (`handler`). When every attempt for an incoming request is a failed attempt, token-gate refuses the request
  with HTTP status 503 and the reason code `POLICY_UNAVAILABLE`.

### Implementation notes

Adds no requirement. Give each attempt its own `context.WithTimeout` of 5 seconds, derived from the context of the
incoming request, so that R2 applies to each attempt rather than to the whole sequence of attempts. Let
`internal/policyclient` return one sentinel error, such as `ErrPolicyUnavailable`, wrapped around the error of the last
attempt, once it has made its last retry. `internal/handler` can then match it with `errors.Is` and build the response
that R3 requires. A wait between attempts, and whether that wait grows, is the implementer's choice. Any wait adds to
the worst-case latency named under **Negative**. A test against an `httptest.Server` that fails a set number of times,
or holds a response past 5 seconds, can show R1, R2, and R3.

### Justification

The meeting notes record the decision and the platform team's approval, but not the reasons. The reasons in this
section are inferences for the team to confirm.

A short failure of the policy service, such as a dropped connection or a restart, often passes within seconds. A retry
lets the request through in that case instead of refusing it (R1). A fixed limit on retries keeps token-gate from
adding load to a policy service that is already failing (R1). A time limit on each attempt keeps one slow response from
holding the request until the client gives up (R2). Refusing the request keeps a request that no policy evaluated from
getting through (R3). The status 503 tells the client that the failure is temporary and that it can try again later,
and the reason code `POLICY_UNAVAILABLE` lets the client and an operator tell this failure from a refused token (R3).

### Alternatives considered

- **A1. Let the request through when the policy service cannot be reached (fail open).** Rejected by R3: the request
  would reach the service behind token-gate without any policy evaluation.
- **A2. Refuse the request after the first failed attempt, with no retry.** Rejected by R1: a short failure of the
  policy service would refuse requests that a retry would have let through.

## Consequences

Negative:

- When the policy service is down or slow, a request waits up to (`<retry count>` + 1) × 5 seconds, plus any wait
  between attempts, before token-gate refuses it (R1, R2). This is the cost of letting a request through after a short
  failure.
- During an outage of the policy service, token-gate sends it up to `<retry count>` + 1 requests for each incoming
  request (R1).
- While the policy service cannot be reached, token-gate refuses every request whose token it checks (R3). The service
  behind token-gate is unavailable for that time, in return for no request getting through unevaluated.

## Open points

- **O1.** How many retries does `internal/policyclient` make after the first attempt? The notes say "a few times". R1
  uses the placeholder `<retry count>`, and the cost under **Negative** depends on it. The team that held the meeting,
  with the platform team's approval, decides. Affects R1.
- **O2.** Which failures count as a failed attempt? The term assumes a timeout under R2, a connection or transport
  error, and an HTTP 5xx response. Other answers are to add HTTP 429, or to leave out some 5xx statuses, such as 501,
  that a retry cannot fix. The team that held the meeting decides. Affects the term **failed attempt**, R1, and R3.
- **O3.** Where does the response carry the reason code `POLICY_UNAVAILABLE`? R3 assumes the same field of the error
  response that `internal/handler` uses for its other reason codes. Another answer is a response header. The team that
  owns the response format of token-gate decides. Affects R3.
````

### Message to the user

I wrote the record as `docs/adr/0001-retry-policy-service-calls-then-refuse-with-503.md`. The repository had no records, so this one uses the default location and numbering.

**Status.** I left the status at `Proposed` even though the platform team approved the decision. Three open points block acceptance:

- **O1:** how many retries? The notes only say "a few times", so R1 uses the placeholder `<retry count>`.
- **O2:** which failures trigger a retry? I assumed timeouts, connection or transport errors, and HTTP 5xx.
- **O3:** where in the response does the reason code `POLICY_UNAVAILABLE` go? I assumed the same field the handler uses for its other reason codes.

Once these are answered and the team signs off, the status can change to `Accepted` with the date.

**Reasons are my guesses.** The meeting notes give no reasons. I wrote the Justification and the two rejected alternatives (letting the request through, and not retrying at all) from my own reasoning, and the record says so. Please confirm or correct them.

**Left out:**
- **Owner and approvers:** the repository doesn't ask for those fields, so I didn't include them.
- **Confirmation:** there's no section yet because no test exists for these rules. Add one when the tests are written.

**Questions:**

1. What is the retry count (O1), which failures count as a failed attempt (O2), and where does the reason code go (O3)?
2. Should I add a guide for the records, as `docs/adr/README.md`? It would map the rules' layers (`policyclient`, `handler`) to their paths. It would also commit the team to a process: every commit message and pull request description that changes code under those paths would end with `Implements:` and `Defers:` trailers naming the rules it brings or postpones. Without a guide, the records still have numbered rules, and no change needs the trailers.
