### File: docs/adr/0001-retry-failed-policy-service-calls.md

````markdown
# Retry failed calls to the policy service, and refuse the request with HTTP 503 when every retry fails

## Status

Proposed

### Owner

`<owner>`

### Participants and approvers

- Platform team, `<platform team account>`: approves R1 to R4.

## Context

token-gate checks the token of each incoming request before policy evaluation. `internal/policyclient` calls the
policy service over HTTP, and `internal/handler` turns the errors of `internal/policyclient` into responses.

A call to the policy service can fail when the service is slow, restarting, or unreachable. The team met to settle how
long one call may take, whether a failed call is retried, and what the caller of token-gate receives when the policy
service stays unavailable.

## Decision

We will time out each call to the policy service after 5 seconds and retry a failed call a fixed number of times. When
every call for one incoming request has failed, we will refuse that request with HTTP 503 and the reason code
`POLICY_UNAVAILABLE`.

### Terms

- **policy call**: one HTTP request that `internal/policyclient` sends to the policy service, from the moment it starts
  sending the request until it has received the complete response or has abandoned the call. Each retry is a policy
  call of its own.
- **policy check**: every policy call that token-gate makes to evaluate one incoming request: the first policy call and
  each retry of it.
- **failed policy call**: a policy call that R2 classes as failed.

### Rules

#### Timeout

- **R1** (`policyclient`). `internal/policyclient` abandons a policy call that has not received a complete response 5
  seconds after the call started.

#### Failed policy calls

- **R2** (`policyclient`). A policy call is a failed policy call when `internal/policyclient` abandons it under R1, when
  it ends in a connection or transport error, or when the policy service responds with an HTTP status from 500 to 599.
  A policy call that ends with any other response is not a failed policy call, and `internal/policyclient` does not
  retry it.

#### Retries

- **R3** (`policyclient`). After a failed policy call, `internal/policyclient` sends another policy call for the same
  policy check, until one policy call is not a failed policy call or the policy check has made `<retry count>` retries.
  A policy check makes at most `<retry count>` + 1 policy calls.

#### Refusal

- **R4** (`policyclient`, `handler`). When every policy call of a policy check is a failed policy call and the policy
  check has made `<retry count>` retries, token-gate refuses the incoming request with HTTP status 503 and the reason
  code `POLICY_UNAVAILABLE`, and the incoming request does not reach policy evaluation.

### Implementation notes

Adds no requirement. Give each policy call its own context with a 5-second deadline, derived from the context of the
incoming request, rather than one deadline for the whole policy check. Let `internal/policyclient` return a sentinel or
typed error once the retries are spent, and let `internal/handler` map it with `errors.Is` or `errors.As` to the
response that R4 requires. A test that runs the client against an `httptest.Server` which delays, closes the connection,
or responds with 503 covers R1 to R4 without network access.

### Justification

A fixed timeout keeps one slow policy call from holding an incoming request open without bound (R1). Most failures of
an HTTP call to a service that is restarting or overloaded are brief, so a retry often succeeds where the first call
failed (R3). A 4xx response or a decision from the policy service is an answer, and the same request would get the same
answer again, so only a timeout, a transport error, or a 5xx response is retried (R2). token-gate decides access, and a
request that skips policy evaluation would be let through without a decision, so a request whose policy check fails is
refused (R4). HTTP 503 tells the caller that the failure is temporary and that a later attempt can succeed, and
`POLICY_UNAVAILABLE` lets the caller tell this refusal apart from other 503 responses (R4).

### Alternatives considered

- **A1. Let the incoming request through when the policy service is unavailable (fail open).** Rejected by R4: a request
  that no policy evaluated would be allowed.
- **A2. Refuse the incoming request after the first failed policy call.** Rejected by R3: a brief failure of the policy
  service would refuse requests that a retry would have let through.
- **A3. Retry every policy call that does not return an allow decision, 4xx responses included.** Rejected by R2: a 4xx
  response returns the same answer on every retry, and the retries only add latency and load.

## Consequences

Negative:

- An incoming request whose policy check fails waits up to (`<retry count>` + 1) × 5 seconds, plus any delay between
  retries, before token-gate refuses it (R1, R3, R4).
- During an outage of the policy service, token-gate refuses every incoming request that needs a policy check (R4), so
  the availability of token-gate depends on the availability of the policy service.
- During an outage, each incoming request sends up to `<retry count>` + 1 policy calls, which adds load to a policy
  service that is already failing (R3).

## Open points

- **O1.** How many retries does a policy check make? The meeting settled "a few". The team decides, and the platform
  team approves. Affects R3, R4.
- **O2.** R2 assumes that a timeout, a connection or transport error, and an HTTP status from 500 to 599 are the
  failures to retry. Other answers are to also retry HTTP 429, or to retry only timeouts and transport errors and not
  5xx responses. The team decides. Affects R2, R3, R4.
- **O3.** Should there be a delay between retries, or a deadline for the whole policy check? The answers under
  consideration are no delay, a fixed delay, and exponential backoff with jitter, each with or without an overall
  deadline. Until a rule states one, the delay is the implementer's choice. The team decides. Affects R3.
- **O4.** Where does the response carry the reason code `POLICY_UNAVAILABLE`? R4 assumes the place where token-gate's
  other refusals carry their reason codes. The other answer is a response header. The team decides with the owners of
  the callers that read the reason code. Affects R4.
````

### Message to the user

I drafted ADR-0001 as `docs/adr/0001-retry-failed-policy-service-calls.md`. The repository had no records yet, so it uses the default location and the full template. Its status is `Proposed`. Open points O1 to O4 block acceptance.

Questions:

1. **Owner:** The notes leave the owner unsettled. Which GitHub account owns this record? For now the Owner field holds the placeholder `<owner>`.
2. **Platform team:** Which account or team handle should go on the approver line? Does the team approve all of R1 to R4?
3. **Retry count (O1):** The notes say "a few times". How many retries exactly? R3 and R4 use the placeholder `<retry count>` until you tell me, and so does the worst-case latency under Negative.
4. **Which failures to retry (O2):** I assumed that a timeout, a transport error, and an HTTP 5xx response count as failures. A 4xx response or a decision is not retried. Is that right, and should HTTP 429 also be retried?
5. **Backoff and overall deadline (O3):** The notes set no delay between retries and no limit for the whole policy check. Do you want one? Without a rule, the implementer chooses.
6. **Reason code location (O4):** Should `POLICY_UNAVAILABLE` go in the same place as token-gate's other refusal reason codes, or in a header?
7. **Reading guide:** Do you want a reading guide in `docs/adr/README.md` that maps layers (such as `policyclient` → `internal/policyclient`, `handler` → `internal/handler`)? If you add it, the team commits to ending every commit message and pull request description that touches those paths with `Implements:` and `Defers:` trailers that name the rules. Without the guide, the records still bind, but no change owes the trailers.

The record has no Confirmation section yet because no test for these rules exists. Add the tests to it when they land.
