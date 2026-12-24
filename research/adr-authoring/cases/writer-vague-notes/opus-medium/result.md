### File: docs/adr/0001-retry-policy-service-calls.md

````markdown
# Retry failed policy service calls, then refuse the request with HTTP 503

## Status

Proposed

## Context

token-gate checks the token of each request before policy evaluation. `internal/policyclient` calls the policy service
over HTTP, and `internal/handler` turns its errors into responses. When a call fails, token-gate has no policy decision
for the request.

## Decision

We will limit the duration of each call to the policy service, retry a failed call a fixed number of times, and refuse
the request with HTTP 503 when every retry has failed.

### Terms

- **attempt**: one HTTP request from token-gate to the policy service. The first call for a client request and each
  retry are separate attempts.
- **failed attempt**: an attempt that ends without a policy decision, for example because of a connection error, a
  timeout, an HTTP error status, or a response body that token-gate cannot read. An attempt that returns a decision to
  deny is not a failed attempt. Neither is an attempt that token-gate cancels because its client has disconnected.

### Rules

#### Calls to the policy service

- **R1** (`policyclient`). After a failed attempt, the policy client makes another attempt for the same client request,
  up to `<retry count>` retries after the first attempt.
- **R2** (`policyclient`). The policy client ends an attempt that has not received the complete response within
  5 seconds of the start of that attempt, connection setup included.

#### Response to the client

- **R3** (`handler`). When the first attempt and every retry that R1 allows are failed attempts, token-gate refuses the
  client request with HTTP status 503 and the reason code `POLICY_UNAVAILABLE`.

## Consequences

Negative:

- A client can wait 5 seconds for each attempt, plus any delay between attempts, before it receives the 503 response
  (R1, R2, R3). In return, a request can still succeed when a failure of the policy service is brief.

## Open points

- **O1.** How many retries follow the first attempt? The meeting notes say "a few times". The platform team decides the
  value of `<retry count>`. Affects R1 and R3.
- **O2.** Which failures are retried? The record assumes every failed attempt is. The alternative is to retry only
  connection errors, timeouts, and HTTP 5xx statuses, and to refuse the request at once after any other failure. The
  platform team decides. Affects R1 and R3.
- **O3.** Does the 5-second limit apply to each attempt or to all attempts for one client request together? The record
  assumes each attempt. The platform team decides. Affects R1, R2, and R3.
````

### Message to the user

I drafted the decision as `docs/adr/0001-retry-policy-service-calls.md`. The repository had no records, so I used `docs/adr/` and started the numbering at 0001.

The platform team approves the decision, but the status is `Proposed` because three open points block `Accepted`. The platform team needs to answer them:

1. **ADR-0001 O1:** How many retries follow the first attempt? The notes say only "a few times", so ADR-0001 R1 has the placeholder `<retry count>`.
2. **ADR-0001 O2:** Should every failure be retried, or only connection errors, timeouts, and HTTP 5xx statuses? I assumed every failure that leaves token-gate without a policy decision. A decision to deny is not a failure, and I also assumed no retry after the client has disconnected.
3. **ADR-0001 O3:** Does the 5-second limit apply to each attempt or to all attempts together? I assumed each attempt. With 3 retries, for example, a client could wait about 20 seconds for the 503, plus any delay between attempts.

Once these are settled, update the affected rules, remove the open points, set the status to `Accepted`, and add the acceptance date.

I also have three questions about things the notes don't cover:

- **Delay between retries:** Did the team agree on one, such as exponential backoff? The record has no rule for it, so the choice is left to the implementer.
- **Reasons and alternatives:** Why did the team choose this behavior, and did it weigh other options, such as failing without retries or letting requests through while the policy service is down? I left out **Justification** and **Alternatives considered** rather than invent them.
- **Reading guide:** Do you want a `docs/adr/README.md` that maps code paths to records, plus a paragraph in the agent instructions that points to it? By default, it would commit the team to ending every commit message and pull request description for the mapped code with `Implements:` and `Defers:` trailers. You can also adopt the guide without the trailers. I haven't added either file.

The record has no **Confirmation** section because I don't know of any existing tests for these rules. Add the tests there as they land, including after the record is accepted.
