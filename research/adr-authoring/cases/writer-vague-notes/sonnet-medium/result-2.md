### File: docs/adr/0001-retry-failed-policy-calls-then-refuse.md

````markdown
# Retry a failed call to the policy service, then refuse the request with HTTP 503

## Status

Proposed

## Context

token-gate checks the token of each request before policy evaluation. `internal/policyclient` calls the policy service
over HTTP, and `internal/handler` turns the errors of `internal/policyclient` into responses. A call to the policy
service can fail.

## Decision

We will time out each call to the policy service after 5 seconds, retry a failed call, and refuse the request with HTTP
503 when every retry has failed.

### Terms

- **attempt**: one HTTP request from token-gate to the policy service, either the first one or a retry.
- **failed attempt**: an attempt that R2 counts as failed.

### Rules

#### Calls to the policy service

- **R1** (`internal/policyclient`). Each attempt times out when the complete response has not arrived within 5 seconds of
  the start of that attempt.
- **R2** (`internal/policyclient`). An attempt fails when it produces no policy decision: the connection fails, the
  attempt times out, the response status is not 2xx, or the body of a 2xx response cannot be read as a decision. A
  response that carries a decision, including a denial, is not a failed attempt.
- **R3** (`internal/policyclient`). After a failed attempt, the policy client retries, up to `<retry count>` retries
  after the first attempt.

#### Response when the policy service is unavailable

- **R4** (`internal/handler`). When the first attempt and every retry have failed, token-gate refuses the request with
  HTTP 503 and the reason code `POLICY_UNAVAILABLE`.

### Implementation notes

Adds no requirement. Give each attempt its own `context.WithTimeout`, derived from the context of the incoming request.
Return a distinct error from `internal/policyclient` when the last attempt fails, so that `internal/handler` can match
it with `errors.Is`.

## Consequences

Negative:

- A request can wait (1 + `<retry count>`) × 5 seconds, plus any delay between attempts, before token-gate refuses it
  (R1, R3).
- A failing policy service receives up to 1 + `<retry count>` attempts for each request that needs a decision (R3).

## Open points

- **O1.** How many retries follow the first attempt? The notes say "a few times". The platform team decides. Affects R3.
- **O2.** Which outcomes count as a failed attempt? The record assumes every outcome without a policy decision,
  including a 4xx status. The other answer under consideration is to count only connection failures, timeouts, 5xx
  statuses, and unreadable 2xx responses. The platform team decides. Affects R2, and through it R3 and R4.
````

### Message to the user

I drafted ADR-0001 as `Proposed`. You said the platform team approves this, but two open points block `Accepted`:

1. **How many retries (ADR-0001 O1)?** The notes say "a few times", so ADR-0001 R3 has the placeholder `<retry count>`.
2. **What counts as a failure (ADR-0001 O2)?** I assumed any outcome without a policy decision. Should a 4xx really be retried? If not, what response should the caller get for it?

Once both are settled and the platform team has signed off on the final text, the record can move to `Accepted` with that date.

Some other questions:

- **Delay between attempts:** should there be a fixed delay or backoff, or an overall deadline for the request? The record sets neither, so the implementer can choose.
- **Reasons and alternatives:** why retry and then refuse, and did the team weigh other options, such as failing open or not retrying? The notes give neither, so the record has no justification or alternatives section.
- **Reading guide:** do you want a `docs/adr/README.md` so that changes can be checked against these rules? It would also commit the team to ending the commit message and pull request description of every change to the mapped code with `Implements:` and, where needed, `Defers:` trailers. You can also adopt the guide without the trailers.
