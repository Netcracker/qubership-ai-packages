### File: docs/adr/0001-retry-failed-policy-service-calls.md

````markdown
# Retry failed policy service calls and refuse the request if every retry fails

## Status

Proposed

## Context

`token-gate` checks each request’s token before policy evaluation. The policy client calls the policy service over HTTP.
A failed call can leave the handler without a policy decision for the request.

## Decision

We will retry failed calls to the policy service with a separate timeout for each call. If every retry fails, we will
refuse the request.

### Terms

- **Retry** means a call to the policy service after a failed call for the same policy evaluation. The initial call
  precedes the first retry.
- **Failed call** means a call that ends in a transport error or times out under R1.

### Rules

#### Calls to the policy service

- **R1** (`internal/policyclient`). The policy client applies a timeout of 5 seconds to each call to the policy
  service, starting when the call begins.
- **R2** (`internal/policyclient`). After a failed call, the policy client retries the policy evaluation until it
  receives a policy decision or `<retry count>` retries have failed.

#### Response to the caller

- **R3** (`internal/handler`). When the initial call and all `<retry count>` retries fail, the handler refuses the
  request with HTTP 503 and the reason code `POLICY_UNAVAILABLE`.

### Justification

A retry can recover a policy decision after a transient failure (R2). The reason code lets callers distinguish a
failure to obtain a policy decision from a decision to deny the request (R3).

## Consequences

### Negative

- If every call times out, the caller can wait 5 seconds for the initial call and another 5 seconds for each retry
  (R1, R2, R3). The extra wait gives the policy service time to recover.

## Open points

- **O1.** How many retries after the initial call does the platform team approve for R2 and R3? The meeting notes
  leave `<retry count>` open.
- **O2.** For R2 and R3, should the platform team count only transport errors and timeouts as failed calls, as
  drafted, or also count HTTP error responses? If HTTP error responses qualify, which status codes should count?
````

### Message to the user

The platform team approved the decision. ADR-0001 remains **Proposed** pending two details.

- **ADR-0001 O1** — How many retries should the policy client make after the initial call?
- **ADR-0001 O2** — Should the client retry only transport errors and timeouts, as drafted, or also HTTP error responses? Which status codes should qualify?
