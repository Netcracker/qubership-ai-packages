### File: docs/adr/0001-retry-failed-policy-service-calls.md

````markdown
# Retry failed policy service calls and refuse the request if all retries fail

## Status

Proposed

## Context

`token-gate` checks each request's token before policy evaluation. The service calls the policy service over HTTP
to obtain a policy decision for the request.

## Decision

We will retry failed calls to the policy service with a separate timeout for each call. If all retries fail, we will
refuse the request.

### Terms

- **Retry**: a call to the policy service after a failed call for the same policy evaluation. The initial call is
  excluded from the retry count.
- **Failed call**: a call that times out, encounters an HTTP transport error, or ends without a usable policy
  decision. A policy decision that denies the request is a successful result of the call.

### Rules

#### Calls to the policy service

- **R1** (`policyclient`). `internal/policyclient` applies a 5-second timeout to each call to the policy service,
  including the initial call and each retry.
- **R2** (`policyclient`). After a failed call, `internal/policyclient` retries the call if it has made fewer than
  <retry limit> retries for that policy evaluation. It stops retrying when it receives a policy decision or reaches
  the retry limit.

#### Response to the caller

- **R3** (`handler`). If the initial call and all <retry limit> retries fail, `internal/handler` refuses the
  request with HTTP 503 and the reason code `POLICY_UNAVAILABLE`.

## Consequences

Negative:

- If every call times out, the caller can wait longer than 5 seconds for a response. Each retry gives the policy
  service another chance to return a decision (R1, R2).

## Open points

- **O1.** How many retries does the platform team approve after the initial call fails? The count sets the limit
  in R2 and determines when R3 applies.
- **O2.** Which failures does the platform team want to retry under R2 and count toward R3? The draft includes
  every call that ends without a usable policy decision. Should retries cover only timeouts and HTTP transport
  errors, or also cover HTTP error responses and malformed responses?
````

### Message to the user

The platform team approved the decision. ADR-0001 remains `Proposed` until the team resolves two points.

- **ADR-0001 O1** How many retries should follow the initial failed call?
- **ADR-0001 O2** The draft treats any call that ends without a usable policy decision as a failure. Should we retry only timeouts and HTTP transport errors, or also HTTP error responses and malformed responses? If only some HTTP status codes qualify, which ones?
