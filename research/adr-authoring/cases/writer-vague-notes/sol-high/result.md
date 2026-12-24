### File: docs/adr/0001-retry-failed-policy-service-calls.md

````markdown
# Retry failed policy service calls and refuse the request if all retries fail

## Status

Proposed

## Context

`token-gate` checks each request's token before policy evaluation. It calls the policy service over HTTP to obtain a
policy decision.

## Decision

We will retry failed calls to the policy service, with a timeout for each call. If all retries fail, we will refuse
the request.

### Terms

- **Retry**. A call to the policy service after a failed call for the same request. The initial call is separate
  from the retries.
- **Failed call**. A call that ends without a policy decision because of a transport error, a timeout, or an HTTP
  error response. A policy decision that denies the request is a successful call.

### Rules

#### Calls to the policy service

- **R1** (`internal/policyclient`). The policy client sets a timeout of 5 seconds for each call to the policy service,
  including the initial call and each retry.
- **R2** (`internal/policyclient`). After a failed call to the policy service, the policy client retries until it
  receives a policy decision or `<retry count>` retries have failed for the same request.

#### Response to the caller

- **R3** (`internal/handler`). If the initial call to the policy service and all `<retry count>` retries fail, the
  handler refuses the request with HTTP 503 and the reason code `POLICY_UNAVAILABLE`.

## Open points

- **O1.** How many retries does the platform team require after the initial call fails? The team needs to choose
  a positive integer for `<retry count>` in R2 and R3.
- **O2.** Does the platform team want R2 and R3 to cover every HTTP error response that carries no policy decision,
  as drafted, or only specific HTTP status codes? If only specific codes qualify, which ones?
````

### Message to the user

The platform team approved the decision. ADR-0001 remains `Proposed` until the team resolves two questions.

- How many retries should follow the initial failed call?
- Should every HTTP error response without a policy decision trigger a retry, or only specific status codes? Which codes qualify?

The draft treats transport errors and timeouts as failures and a policy denial as a completed evaluation. Does that match the team’s intent?
