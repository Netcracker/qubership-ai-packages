### File: docs/adr/0001-retry-failed-policy-service-calls.md

````markdown
# Retry failed calls to the policy service, then refuse the request with HTTP 503

## Status

Proposed

## Context

token-gate checks the token of each request before policy evaluation. For policy evaluation, `internal/policyclient`
calls the policy service over HTTP, and `internal/handler` turns the errors of `internal/policyclient` into responses.

## Decision

We will limit the duration of each call to the policy service, retry a failed call a fixed number of times, and refuse
the request when every retry has failed.

### Terms

- **call**: one HTTP request from token-gate to the policy service. The first attempt and each retry are separate calls.
- **failed call**: a call that ends without a policy decision that token-gate can read. Examples are a refused
  connection, a timeout, and an HTTP 500 response. A call that returns a decision to deny the request is not a failed
  call.

### Rules

#### Calls to the policy service

- **R1** (`policyclient`). A call that has not completed within 5 seconds of its start times out and is a failed call.
- **R2** (`policyclient`). When the first call for a request is a failed call, the policy client retries it until a call
  returns a policy decision or `<retry count>` retries have failed.

#### Response to the caller

- **R3** (`handler`). When the first call for a request and every retry that R2 allows have failed, the handler refuses
  the request with HTTP 503 and the reason code `POLICY_UNAVAILABLE`.

## Consequences

Negative:

- When every call times out, the caller waits 5 seconds for each call, plus any delay between calls, before it receives
  the refusal (R1, R2). In return, a request can still succeed after a brief failure of the policy service.
- During an outage, each request can cause up to `<retry count>` additional calls to the policy service (R2).

## Open points

- **O1.** What is `<retry count>`, the number of retries after the first call? The meeting notes say "a few times" and
  give no number. The platform team decides. Affects R2 and R3.
- **O2.** Which failures are retried? The definition of **failed call** assumes that every call without a readable
  policy decision is retried, including one that returns an HTTP 4xx status or a malformed body. The alternative is to
  retry only connection errors, timeouts, and HTTP 5xx responses, and to refuse the request at once after any other
  failure. That alternative also needs a status and a reason code for the immediate refusal. The platform team decides.
  Affects R2 and R3.
````

### Message to the user

I drafted `docs/adr/0001-retry-failed-policy-service-calls.md`. The repository has no records yet, so I used `docs/adr/` and started the numbering at 0001.

The status is `Proposed` even though the platform team approves the decision, because two questions block acceptance:

1. **How many retries are allowed after the first call?** The notes say "a few times". ADR-0001 R2 contains the placeholder `<retry count>` until you have a number (ADR-0001 O1). With a 5-second timeout per call, 2 retries mean a caller can wait 15 seconds for the refusal, and 3 retries mean 20 seconds, plus any delay between calls.
2. **Which failures should be retried?** I assumed every call that returns no readable policy decision, including HTTP 4xx responses and malformed bodies. The alternative is to retry only connection errors, timeouts, and HTTP 5xx responses (ADR-0001 O2). If you choose it, which status and reason code should the other failures get?

Once both are answered, update the rules, remove the open points, set the status to `Accepted`, and add the acceptance date.

These questions do not block acceptance, but the answers would improve the record:

- **Why did the team choose this behavior, and did it weigh any alternatives?** Examples would be refusing on the first failure or allowing the request when the policy service is down. The notes give no reasons or alternatives, so I left out both sections.
- **Did the team agree on a delay between retries, or on a limit for the total time?** The notes mention neither, so the record leaves both to the implementer. If either was agreed, it needs a rule.

The record does not name the platform team as approver, because the repository has no convention that asks for that field. I had no access to the code, so I have not checked whether it already follows these rules, and the record names no tests.
