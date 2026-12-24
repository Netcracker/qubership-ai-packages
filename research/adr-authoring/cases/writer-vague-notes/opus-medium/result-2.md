### File: docs/adr/0001-refuse-requests-when-policy-service-unavailable.md

````markdown
# Refuse a request with HTTP 503 when the policy service stays unavailable after retries

## Status

Proposed

## Context

token-gate checks the token of each request before policy evaluation. Policy evaluation needs an HTTP call to the
policy service, so a request can have a valid token and still get no policy decision. `internal/policyclient` makes the
call, and `internal/handler` turns its errors into responses.

## Decision

We will limit the time of each call to the policy service, retry a failed call a fixed number of times, and refuse the
request with a dedicated reason code when every retry has failed.

### Terms

- **policy call**: one HTTP request from token-gate to the policy service. The first try and each retry are separate
  policy calls.
- **failed policy call**: a policy call that ends without a complete HTTP response, or that returns a 5xx status. A
  policy call that ends because the client canceled its own request to token-gate is not a failed policy call.

### Rules

#### Calls to the policy service

- **R1** (`internal/policyclient`). A policy call that has not received a complete HTTP response within 5 seconds of its
  start is aborted. Each retry has its own 5 seconds.
- **R2** (`internal/policyclient`). After a failed policy call, the policy client retries until a policy call does not
  fail or it has made `<retry count>` retries for the request. The first policy call does not count as a retry.

#### Response to the client

- **R3** (`internal/handler`). When the first policy call and every retry that R2 allows have failed, the handler
  refuses the request with HTTP 503 and the reason code `POLICY_UNAVAILABLE`.

## Consequences

Negative:

- While the policy service is unavailable, requests with a valid token are refused too (R3). In return, no request
  proceeds without a policy decision.
- A client can wait 5 seconds for the first policy call and up to 5 seconds more for each retry, plus any delay between
  them, before it receives the 503 (R1, R2). In return, a brief failure of the policy service need not fail the request.
- Retries add load to a policy service that is already failing (R2).

## Open points

- **O1.** How many retries follow the first failed policy call? The meeting notes say "a few times". The platform team
  sets `<retry count>`. Affects R2 and R3.
- **O2.** Which outcomes count as a failed policy call? The record assumes the definition under **Terms**: no complete
  response, or a 5xx status. The alternatives are to count only calls with no complete response, or to also count
  429 responses or responses whose body cannot be parsed. The platform team decides. Affects R2 and R3.
- **O3.** Does the policy client wait between retries? The record assumes that the delay is the implementer's choice.
  The alternatives are to require an immediate retry, a fixed delay, or an exponential backoff with a stated maximum.
  The platform team decides. Affects R2.
````

### Message to the user

I drafted the repository's first decision record, `docs/adr/0001-refuse-requests-when-policy-service-unavailable.md`. With no existing records to follow, I used `docs/adr/` and a four-digit number.

The status is `Proposed`, although the platform team approves the decision, because three open points block `Accepted`. Please settle these with the platform team:

1. **How many retries do you want (ADR-0001 O1)?** The notes say "a few times", so ADR-0001 R2 contains the placeholder `<retry count>`. The number also sets the longest wait: with 2 retries, a client could wait 15 seconds for the 503, plus any delay between retries.
2. **Which failures are retried (ADR-0001 O2)?** I assumed calls with no complete response, including timeouts, and 5xx responses. I excluded calls that end because the client canceled its request.
3. **Is there a required delay between retries (ADR-0001 O3)?** The notes don't mention one, so I left it to the implementer.

I also have two questions about the record's content:

- **Did the team consider other options, such as letting requests through when the policy service is down, and why did it reject them?** The notes give no alternatives or reasons, so I left out those sections. If you send me the reasons, I can add them.
- **Does token-gate already have a standard place for reason codes in its responses?** The notes don't say where `POLICY_UNAVAILABLE` goes, so ADR-0001 R3 requires only the code. If this decision also needs to define the response field, the rule should name it.

The record has no **Confirmation** section because I don't know of any tests that cover these rules. Add the tests there when they land. Once the open points are settled, remove them, set the status to `Accepted`, and add the acceptance date.
