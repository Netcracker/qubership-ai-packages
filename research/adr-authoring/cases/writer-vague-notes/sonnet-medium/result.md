### File: docs/adr/0001-retry-policy-service-calls-then-refuse-the-request.md

````markdown
# Retry failed calls to the policy service, then refuse the request

## Status

Proposed

## Context

token-gate checks the token of each request before policy evaluation. `internal/policyclient` calls the policy service
over HTTP, and `internal/handler` turns the errors of `internal/policyclient` into responses. A call to the policy
service can fail, so token-gate needs a limit on how long it waits and a defined response when it gets no result.

## Decision

We will limit each call to the policy service to 5 seconds, retry a failed call, and refuse the request with HTTP 503
when every retry has failed.

### Terms

- **request**: an incoming request whose token token-gate checks.
- **attempt**: one HTTP call from token-gate to the policy service for a request, either the first call or a retry.
- **retry**: an attempt for a request after the first attempt for that request.
- **failed attempt**: an attempt that fails as R2 states.

### Rules

#### Calls to the policy service

- **R1** (`policyclient`). An attempt times out when it has not received the complete response 5 seconds after it
  starts.
- **R2** (`policyclient`). An attempt fails when it times out, ends with a transport error such as a refused connection,
  or receives a 5xx status.
- **R3** (`policyclient`). After a failed attempt, token-gate retries the call until an attempt does not fail or it has
  made `<retry count>` retries for the request.

#### Response to the caller

- **R4** (`handler`). When the first attempt and every retry for a request have failed, token-gate refuses the request
  with HTTP 503 and the reason code `POLICY_UNAVAILABLE`.

## Consequences

Negative:

- While the policy service is slow or unreachable, a caller can wait for every attempt to time out before receiving the
  503 response (R1, R3, R4). With `n` retries, that is `5 × (n + 1)` seconds plus any delay between attempts.
- Retries add load on a policy service that is already failing (R3).

## Open points

- **O1.** How many retries does token-gate make for one request? The meeting notes say "a few". The platform team
  decides. Affects R3.
- **O2.** Which outcomes make an attempt fail? R2 assumes timeouts, transport errors, and 5xx statuses. The other answers
  under consideration add HTTP 429, a response that token-gate cannot parse, or both. The platform team decides. Affects
  R2, R3, and R4.
- **O3.** Does token-gate wait between attempts? The answers under consideration are no required delay (the implementer
  chooses), a fixed delay, and exponential backoff. The platform team decides. Affects R3.
````

### Message to the user

I drafted ADR-0001 as `Proposed`. You said the platform team approves the decision, but these open points block `Accepted`:

1. **Retry count (ADR-0001 O1):** how many retries does "a few" mean? This also sets the worst-case wait: 3 retries would mean at least 20 seconds when every attempt times out. Is that acceptable to your callers?
2. **What counts as a failure (ADR-0001 O2):** the notes don't say, so I assumed timeouts, transport errors, and 5xx statuses. Should HTTP 429 or an unparseable response count too? How token-gate should handle other responses, such as other 4xx statuses, is also undecided, and no rule covers them.
3. **Delay between attempts (ADR-0001 O3):** should there be a fixed delay, backoff, or no requirement?

I also read the 5-second timeout as applying to each attempt, including reading the complete response, not to all attempts together. Please correct ADR-0001 R1 if the meeting meant otherwise.

The record has no justification or alternatives section because the notes give neither. Did the meeting discuss why to retry, or any other option, such as allowing the request when the policy service is unavailable?

The record has no approvers field, since the repository doesn't ask for one. Once the open points are settled and the platform team has signed off on the answers, the status can change to `Accepted`, with that date.

**Do you want a reading guide in `docs/adr/README.md`, with a short pointer to it in the agent instructions?** It would let changes be checked against the numbered rules. It would also commit the team to ending every commit message and pull request description for code under the mapped paths with `Implements:` and `Defers:` trailers, where the change brings or leaves out a rule. You can also have the guide without the trailers. I haven't added either one.
