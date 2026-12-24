### File: docs/adr/0001-retry-policy-service-calls-before-refusing-requests.md

````markdown
# Retry failed policy service calls before refusing the request

## Status

Proposed

## Context

`token-gate` checks each request's token before policy evaluation. The `internal/policyclient` package calls the
policy service over HTTP. The `internal/handler` package converts errors from the policy client into HTTP responses.

## Decision

We will set a timeout for each call to the policy service and retry failed calls. We will refuse the request if every
retry fails.

### Terms

- **Retry**: a call to the policy service after a failed call for the same incoming request. The initial call is
  separate from the retries.

### Rules

#### Calls to the policy service

- **R1** (`internal/policyclient`). The policy client applies a 5-second timeout to each call to the policy service,
  including the initial call and each retry.
- **R2** (`internal/policyclient`). If the initial call to the policy service fails, the policy client retries until
  it receives a policy decision or has made `<retry count>` retries for the incoming request.
- **R3** (`internal/policyclient`). A call to the policy service fails if it times out, encounters a transport error,
  or returns an HTTP response without a policy decision.

#### Response to the caller

- **R4** (`internal/handler`). If the initial call to the policy service and all `<retry count>` retries fail, the
  handler refuses the incoming request with HTTP 503 and the reason code `POLICY_UNAVAILABLE`.

## Consequences

Negative:

- During an outage, retries increase traffic to the policy service and delay the response to the caller. Each retry
  gives the policy service another chance to return a decision for the same request (R1, R2).

## Open points

- **O1.** How many retries does the platform team approve after the initial call? The meeting notes specify
  “a few” retries and leave the exact count open (R2, R4).
- **O2.** Does the platform team want to retry every HTTP response that lacks a policy decision, as R3 assumes,
  or only specific HTTP status codes or response errors? If only specific cases qualify, which ones?
  This choice affects R2, R3, and R4.
````

### Message to the user

The platform team approved the decision. ADR-0001 remains `Proposed` until the team resolves two questions.

- **ADR-0001 O1** — How many retries should the client make after the initial call?
- **ADR-0001 O2** — Should the client retry every HTTP response that lacks a policy decision, or only specific status codes or response errors? Which cases qualify?
