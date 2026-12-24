### File: docs/adr/0001-retry-failed-policy-service-calls.md

````markdown
# Retry failed policy service calls, then refuse the request with HTTP 503

## Status

Proposed

## Context

token-gate checks the token of each request before policy evaluation. Policy evaluation needs an HTTP call to the policy
service, and that call can fail or hang. `internal/policyclient` makes the call, and `internal/handler` turns its errors
into responses.

## Decision

We will limit the duration of each call to the policy service and retry a failed call a fixed number of times. When
every retry has failed, we will refuse the request with HTTP 503 and the reason code `POLICY_UNAVAILABLE`.

### Terms

- **attempt**: one HTTP request to the policy service, either the first one for a policy evaluation or a retry.
- **failed attempt**: an attempt that ends without a complete HTTP response, including one that times out under R1, or
  an attempt that receives a response with a 5xx status. An attempt that receives a complete response with any other
  status is not a failed attempt.

### Rules

#### Calls to the policy service

- **R1** (`policyclient`). An attempt that has not received a complete HTTP response within 5 seconds of its start times
  out: the client cancels it.
- **R2** (`policyclient`). After a failed attempt, the client retries the call until an attempt is not a failed attempt
  or `<retry count>` retries have failed. The first attempt does not count as a retry.

#### Response when the policy service is unavailable

- **R3** (`handler`). When the first attempt and all `<retry count>` retries for a request have failed, the service
  refuses the request with HTTP 503 and the reason code `POLICY_UNAVAILABLE`.

## Consequences

Negative:

- While the policy service is unavailable, token-gate refuses every request that needs policy evaluation, including
  requests that the policy would allow (R3).
- A caller can wait 5 seconds for each attempt, plus any delay between attempts, before it receives the 503 response
  (R1, R2). In return, a brief failure of the policy service does not have to fail the request.
- Retries add load to a policy service that is already failing, up to `<retry count>` extra calls per request (R2).

## Open points

- **O1.** How many times does the client retry after the first attempt fails? The meeting notes say "a few". The answer
  is a whole number that replaces `<retry count>`. The platform team decides. Affects R2 and R3.
- **O2.** Which outcomes count as a failed attempt? The record assumes a missing or incomplete response, a timeout, and
  any 5xx status. The alternatives are to count only a missing or incomplete response and a timeout, or to also count
  429 or a response whose body the client cannot decode. The platform team decides. Affects R2 and R3.
- **O3.** Does the 5-second limit apply to each attempt or to the first attempt and all retries together? The record
  assumes each attempt. The platform team decides. Affects R1 and R2.
````

### Message to the user

I drafted the decision as `docs/adr/0001-retry-failed-policy-service-calls.md`, the first record in the repository. I worked only from your notes and have not seen the code.

The platform team's approval is not enough to mark the record `Accepted` yet, because three points are still open. I left the status at `Proposed`. Once these are answered and the platform team confirms the completed text, set it to `Accepted` and add the acceptance date.

**Questions that block acceptance**

1. How many retries follow the first attempt? The notes say "a few", so ADR-0001 R2 and ADR-0001 R3 contain the placeholder `<retry count>` (ADR-0001 O1).
2. Which outcomes count as a failure? I assumed a missing or incomplete response, a timeout, or any 5xx status. Should 429 or an undecodable response body count too, or should 5xx be left out (ADR-0001 O2)?
3. Does the 5-second timeout apply to each attempt, or to the first attempt and all retries together? I assumed each attempt. With 3 retries, for example, a caller could then wait 20 seconds for the 503, plus any delay between attempts (ADR-0001 O3).

**Questions that do not block acceptance**

4. Do you want to require a delay between retries, such as exponential backoff? The notes don't mention one, so the record leaves it to the implementer.
5. Why did the team choose these values, and did it weigh other options, such as failing on the first error or letting requests through while the policy service is down? The notes give no reasons or alternatives, so the record has neither section.
6. Do you want a reading guide in `docs/adr/README.md`, with a pointer to it from the agent instructions? It would map rules to code paths so that changes can be checked against them. By default, it also commits the team to ending the commit message and pull request description of each change to the mapped code with `Implements` and `Defers` trailers. You can adopt the guide without the trailers.

The record has no **Confirmation** section because I know of no existing tests for these rules. Add entries as the tests land, which is allowed even after acceptance.
