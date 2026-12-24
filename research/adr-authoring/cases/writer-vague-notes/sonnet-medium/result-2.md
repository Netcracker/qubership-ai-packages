### File: docs/adr/0001-refuse-requests-when-policy-service-calls-fail.md

````markdown
# Retry a failed policy service call, then refuse the request with HTTP 503

## Status

Proposed

## Context

token-gate checks the token of each request before policy evaluation. `internal/policyclient` calls the policy service
over HTTP, and `internal/handler` turns the errors of `internal/policyclient` into responses. A call to the policy
service can fail, and token-gate then has no result from policy evaluation for the request.

## Decision

We will limit each call to the policy service to 5 seconds, retry a failed call, and refuse the request with HTTP 503
when every retry has failed.

### Terms

- **attempt**: one HTTP request that token-gate sends to the policy service, either the first one or a retry.
- **failed attempt**: an attempt with one of the outcomes that R1 lists.

### Rules

#### Calls to the policy service

- **R1** (`internal/policyclient`). An attempt fails when it ends in a transport error, such as a refused connection,
  reaches the time limit of R2, or receives a 5xx status.
- **R2** (`internal/policyclient`). The policy client ends an attempt that has not received the complete response
  5 seconds after the attempt started.
- **R3** (`internal/policyclient`). After a failed attempt, the policy client retries the call, up to `<retry count>`
  retries after the first attempt.

#### Response to the caller

- **R4** (`internal/handler`). When the first attempt and every retry that R3 requires have failed, the handler refuses
  the request with HTTP 503 and the reason code `POLICY_UNAVAILABLE`.

### Implementation notes

Adds no requirement. Set the time limit of each attempt with `context.WithTimeout`, on a context derived from the
context of the incoming request. Return a distinct error from `internal/policyclient` when all attempts have failed, so
that `internal/handler` can match it with `errors.Is` or `errors.As`.

## Consequences

Negative:

- A caller can wait for `<retry count>` + 1 attempts of up to 5 seconds each, plus any delay between attempts, before
  receiving the 503 (R2, R3, R4).
- While calls to the policy service keep failing, token-gate refuses the affected requests, so its availability depends
  on the availability of the policy service (R4).

## Open points

- **O1.** How many retries follow the first attempt? The meeting notes say "a few times". The platform team decides.
  Affects R3 and R4.
- **O2.** Which outcomes make an attempt fail? R1 assumes transport errors, time limit expiry, and 5xx statuses. The
  answers under consideration are that set, or that set extended with 429, other non-2xx statuses, or a response body
  that the policy client cannot read. The platform team decides. Affects R1, R3, and R4.
````

### Message to the user

I drafted ADR-0001 as `Proposed`. It can't be `Accepted` until these two open points are settled:

1. **Retry count (ADR-0001 O1):** how many retries follow the first attempt? The notes only say "a few times", so ADR-0001 R3 has a `<retry count>` placeholder.
2. **What counts as a failure (ADR-0001 O2):** I assumed transport errors, timeouts, and 5xx statuses. Should 429, other non-2xx statuses, or an unreadable response body also count? Whatever stays outside ADR-0001 R1 is not covered by the retry or the 503 rule, so also say how token-gate should treat those responses.

Other questions:

- **Approval:** has the platform team already signed off, or are they the team that still needs to? If they have, I can set `Accepted` and the acceptance date once both open points are closed.
- **Delay and total time:** should there be a backoff between retries, or an overall deadline across all attempts? The notes set neither, so the draft leaves the delay to the implementer and sets no overall deadline.
- **Reasons and alternatives:** why did the team choose to refuse the request, and did it weigh anything else, such as letting the request through or using a cached result? The notes don't say, so the record has no justification or alternatives section.
- **Reading guide:** do you want a `docs/adr/README.md` so that changes can be checked against these rules? It would commit the team to ending every commit message and pull request description for changes under the mapped paths with `Implements` and `Defers` trailers (only where a change brings or leaves out a rule). It would also add a short paragraph to the repository's agent instructions.

I had no repository checkout, so I haven't checked whether the code already retries, times out, or returns this response. The record also has no confirmation section, because I don't know of any tests for these rules.
