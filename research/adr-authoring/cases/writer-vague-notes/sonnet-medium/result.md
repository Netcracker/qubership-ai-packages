### File: docs/adr/0001-retry-policy-service-calls-and-refuse-with-503.md

````markdown
# Retry failed policy service calls, and refuse the request with HTTP 503 when every retry fails

## Status

Proposed

## Context

`token-gate` checks the token of each request before policy evaluation. `internal/policyclient` calls the policy service
over HTTP, and `internal/handler` turns the errors of that package into responses. A call to the policy service can
fail, and `token-gate` then has no policy decision for the request.

### Premises

- **P1** (R2). A policy service call is safe to repeat: repeating it for the same request has no side effect and does
  not make the decision wrong. No source confirms this yet. If it does not hold, the retries of R2 can repeat side
  effects or return a decision that differs from the one for the first call.

## Decision

We will give each call to the policy service a timeout, retry a failed call, and refuse the request when every retry has
failed.

### Terms

- **failed call**: a call to the policy service that ends without a policy decision, because of a connection error, the
  timeout of R1, or a response that carries no decision, such as any HTTP error status. A response that denies the
  request carries a decision.
- **retry**: a further call to the policy service for the same request after a failed call.

### Rules

#### Calls to the policy service

- **R1** (`internal/policyclient`). Each call to the policy service, including each retry, times out after 5 seconds.
- **R2** (`internal/policyclient`). After a failed call, the policy client retries until a call returns a policy decision
  or `<retry count>` retries have failed.

#### Refusal

- **R3** (`internal/handler`). When the first call and every retry have failed, the handler refuses the request with
  HTTP 503 and the reason code `POLICY_UNAVAILABLE`.

### Implementation notes

Adds no requirement. A test server that delays its response or returns an error status can exercise R1, R2, and R3. To
keep the tests fast, let them shorten the timeout, and check the 5-second value of the production configuration
separately.

## Consequences

Negative:

- While the policy service is unavailable, a refusal can take 5 seconds for each of the calls, which is the first call
  plus `<retry count>` retries, plus any delay between them (R1, R2).
- Retries send more calls to a policy service that is already failing (R2).

## Open points

- **O1.** What is `<retry count>`, the number of retries after the first call? The meeting notes say "a few times". The
  platform team decides. Affects R2 and R3.
- **O2.** Which outcomes are a failed call? This record assumes every outcome without a policy decision, including any
  HTTP error status. The other answer under consideration retries only connection errors, timeouts, and HTTP 5xx, and
  then needs a rule for how the request is refused after other errors. The platform team decides. Affects R2 and R3.
- **O3.** Is a policy service call safe to repeat (P1)? The platform team verifies it, or names who does. The evidence is
  the policy service's API documentation or a recorded observation that names its version. Affects R2.
````

### Message to the user

I drafted the record as `Proposed`, although the notes say the platform team approves the decision. It can move to `Accepted` once these open points are settled:

1. **Retry count (ADR-0001 O1):** how many retries follow the first call? "A few" isn't something code can be checked against, so ADR-0001 R2 has a placeholder.
2. **What counts as a failure (ADR-0001 O2):** should an HTTP 4xx from the policy service be retried? I assumed every outcome without a policy decision is retried, and that an explicit deny is not.
3. **Safe to repeat (ADR-0001 O3):** can the platform team point to documentation showing that repeating a policy call is harmless?

Two further questions don't block acceptance as the record stands:

- **Delay and total time:** should there be a backoff between retries, or an overall deadline for the request? The notes mention neither, so the record leaves the delay to the implementer and sets no overall deadline.
- **Alternatives:** did the meeting weigh any other option, such as allowing the request when the policy service is unavailable, or using a cached decision? The notes show none, so the record lists none and gives no justification for the choice. If you have the reasons, I can add them.

I left out the approver heading because the repository has no records or guide that ask for one.
