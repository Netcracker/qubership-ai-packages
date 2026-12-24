### File: docs/adr/0001-retry-policy-service-calls.md

````markdown
# Retry failed calls to the policy service, then refuse the request with HTTP 503

## Status

Proposed

## Context

token-gate checks the token of each request before policy evaluation. The policy client, `internal/policyclient`, calls
the policy service over HTTP. The handler, `internal/handler`, turns the policy client's errors into responses. A call
to the policy service can fail or hang, and the request then has no policy decision.

## Decision

We will limit each call to the policy service to 5 seconds and retry a failed call a fixed number of times. When every
retry has failed, we will refuse the request with HTTP 503 and the reason code `POLICY_UNAVAILABLE`.

### Terms

- **call**: one HTTP request from token-gate to the policy service. Each retry is a call of its own.
- **policy decision**: an answer from the policy service that allows or denies the request. A denial is a policy
  decision.
- **failed call**: a call that ends without a policy decision, whatever the cause. Examples are a refused connection, a
  timeout, an HTTP 500 response, and a response body that cannot be parsed.

### Rules

#### Calls to the policy service

- **R1** (`policyclient`). The policy client ends a call to the policy service that has not returned a complete response
  within 5 seconds of its start, and treats it as a failed call.
- **R2** (`policyclient`). When the first call to the policy service for a request is a failed call, the policy client
  retries it until a call returns a policy decision or `<retry count>` retries have failed.

#### Response to the client

- **R3** (`handler`). When the first call to the policy service and every retry that R2 allows have failed, the handler
  refuses the request with HTTP 503 and the reason code `POLICY_UNAVAILABLE`.

## Consequences

Negative:

- When the policy service hangs, a client can wait 5 seconds for the first call and 5 seconds for each retry, plus any
  delay between calls, before it receives the HTTP 503 response (R1, R2, R3). In return, a brief failure of the policy
  service does not refuse the request if a retry succeeds.

## Open points

- **O1.** How many retries follow the first failed call? The meeting notes give no number, only "a few times". The
  platform team decides. Affects R2 and R3.
- **O2.** Which failures are retried? The record assumes that every failed call is. The alternative is to retry only
  failures that may be temporary, such as a refused connection, a timeout, or an HTTP 5xx response, and to refuse the
  request at once after any other failure, such as an HTTP 400 response. The platform team decides. Affects R2 and R3.
- **O3.** Does the 5-second limit apply to each retry separately? The record assumes that it does. The alternative is
  one 5-second limit for the first call and all its retries together. The platform team decides. Affects R1 and R2.
````

### Message to the user

I drafted the decision as `docs/adr/0001-retry-policy-service-calls.md`. The repository had no records, so I used `docs/adr/` and started the numbering at 0001.

The status is `Proposed`, even though the notes say the platform team approves. Three open points block `Accepted`, and the platform team needs to answer them:

1. **How many retries are allowed after the first failed call?** The notes say "a few times", so ADR-0001 R2 contains the placeholder `<retry count>` (ADR-0001 O1).
2. **Should every failure be retried, or only those that may be temporary?** I assumed every failure, including an HTTP 400 response or an unreadable body from the policy service. A denial is a valid answer and is never retried (ADR-0001 O2).
3. **Does the 5-second timeout apply to each retry separately, or to the first call and all retries together?** I assumed each one separately. With 3 retries, for example, a client could wait 20 seconds for the 503, plus any delay between calls (ADR-0001 O3).

Two more questions could add to the record, but do not block it:

- **Should there be a required delay or backoff between retries?** The notes don't mention one, so the record leaves it to the implementation. If the team wants a specific delay, it needs a rule.
- **Did the meeting weigh any alternatives, such as refusing on the first failure or letting requests through when the policy service is down?** The notes give no alternatives and no reasons for the choice, so I left out those sections. If you send me the reasons, I can add them.

The record does not name the platform team as approver, because the repository has no convention that asks for it. It also has no **Confirmation** section, because I know of no existing tests for these rules. Add the tests there when they land.

Once the open points are settled and the platform team signs off on the final text, set the status to `Accepted` and add the acceptance date.
