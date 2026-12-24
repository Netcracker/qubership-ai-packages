### File: docs/adr/0001-retry-policy-service-calls.md

````markdown
# Retry failed policy service calls, then refuse the request with HTTP 503

## Status

Proposed

## Context

token-gate checks the token of each request before policy evaluation. A separate policy service evaluates the policy,
and token-gate calls it over HTTP. `internal/policyclient` makes the calls, and `internal/handler` turns its errors into
responses. A call can fail or hang while the request waits for a policy decision.

## Decision

We will limit each call to the policy service to 5 seconds, retry a failed call a fixed number of times, and refuse the
request with HTTP 503 when every retry has failed.

### Terms

- **incoming request**: a request that token-gate receives and that needs a policy decision.
- **policy decision**: the policy service's answer for an incoming request, whether it allows or denies the request.
- **policy call**: one HTTP request from token-gate to the policy service for a policy decision. The first call and each
  retry are separate policy calls.
- **failed policy call**: a policy call that fails under R2.
- **retry**: a policy call made after a failed policy call for the same incoming request. The first policy call is not a
  retry.

### Rules

#### Policy calls

- **R1** (`internal/policyclient`). The policy client stops a policy call that has not received the complete response
  within 5 seconds of its start. Each retry gets its own 5 seconds.
- **R2** (`internal/policyclient`). A policy call fails when it ends without a policy decision, whatever the cause: a
  timeout, a connection error, an HTTP error status, or a response that the policy client cannot read as a policy
  decision. A policy decision that denies the incoming request is not a failure.
- **R3** (`internal/policyclient`). After a failed policy call, the policy client retries until a policy call returns a
  policy decision or it has made `<retry count>` retries for the incoming request. It makes no further policy call for
  that incoming request.

#### Response when the retries are exhausted

- **R4** (`internal/handler`). When the first policy call and all `<retry count>` retries for an incoming request have
  failed, token-gate refuses the incoming request with HTTP status 503 and the reason code `POLICY_UNAVAILABLE`.

## Consequences

Negative:

- An incoming request can wait 5 seconds for each policy call, plus any delay between retries, before token-gate refuses
  it (R1, R3). In return, a failure that ends before the retries run out does not cause a refusal.
- Retries send more calls to a policy service that is already failing (R3).
- During a longer outage of the policy service, token-gate refuses requests even when their tokens are valid (R4).

## Open points

- **O1.** How many retries does the policy client make after the first policy call? The meeting notes say "a few times".
  The platform team decides the value of `<retry count>`. Affects R3 and R4.
- **O2.** Which failures are retried? R2 assumes every policy call that ends without a policy decision. The alternative
  is to retry only timeouts, connection errors, and HTTP 5xx statuses, and to refuse the incoming request without a
  retry after any other failure. That answer also needs a status and a reason code for the refusal. The platform team
  decides. Affects R2, R3, and R4.
````

### Message to the user

I drafted the decision as `docs/adr/0001-retry-policy-service-calls.md`. The repository has no records yet, so I used `docs/adr/` and number 0001.

The status is `Proposed` even though the platform team approves the decision, because two open points block acceptance. Once they are settled, set the status to `Accepted` and add the acceptance date.

**Questions that block acceptance**

1. How many retries are "a few", not counting the first call? ADR-0001 R3 and ADR-0001 R4 contain the placeholder `<retry count>` until you choose (ADR-0001 O1). With N retries, a request can wait up to 5 × (N + 1) seconds, plus any delay between retries, before it gets the 503.
2. Should every failure be retried? I assumed yes, including HTTP 4xx statuses and unreadable responses (ADR-0001 R2, ADR-0001 O2). The alternative is to retry only timeouts, connection errors, and 5xx statuses. In that case, which status and reason code should the other failures get?

**Other questions**

3. Did you mean 5 seconds for each attempt? I read "each call" that way, so every retry gets its own 5 seconds (ADR-0001 R1). If 5 seconds should cover all attempts together, ADR-0001 R1 must change before acceptance.
4. Do you want to fix the delay between retries, such as an exponential backoff? The notes do not mention one, so the record leaves it to the implementer.
5. Should retries stop when the client disconnects? ADR-0001 R3 makes no exception for that case. If they should stop, it needs one.
6. Did the meeting weigh any alternatives, such as refusing on the first failure or allowing requests while the policy service is down? The notes give no alternatives and no reasons for the choice, so I left out **Alternatives considered** and **Justification**. If you send me the reasons, I can add both sections.

I did not see the code, so I have not checked whether it already meets these rules. The record has no **Confirmation** section because I know of no existing tests for them.
