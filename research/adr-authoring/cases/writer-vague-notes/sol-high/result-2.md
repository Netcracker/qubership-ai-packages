### File: docs/adr/0001-retry-failed-policy-service-calls.md

````markdown
# Retry failed policy service calls and refuse the request if every retry fails

## Status

Proposed

## Context

`token-gate` checks each request's token before policy evaluation. The policy client calls the policy service over HTTP.
The handler converts errors from the policy client into HTTP responses.

## Decision

We will give each call to the policy service its own timeout and retry failed calls up to a fixed limit.
We will refuse the request if every retry fails.

### Terms

- **Retry**. A call to the policy service after the initial call for the same request.
- **Failed call**. A call that meets the conditions in R2.

### Rules

#### Calls to the policy service

- **R1** (`internal/policyclient`). The policy client applies a 5-second timeout to each call to the policy service,
  including the initial call and each retry.
- **R2** (`internal/policyclient`). The policy client treats a call as failed if it ends without a policy decision,
  including when the call times out.
- **R3** (`internal/policyclient`). After a failed call, the policy client retries until it receives a policy decision
  or `<retry count>` retries have failed for the same request.

#### Response to the caller

- **R4** (`internal/handler`). When the initial call and all `<retry count>` retries fail, the handler refuses the
  request with HTTP 503 and the reason code `POLICY_UNAVAILABLE`.

## Consequences

Negative

- If every call times out, the caller can wait 5 seconds for the initial call and another 5 seconds per retry before
  the handler refuses the request (R1, R3, R4). Each retry gives the policy service another chance to return a decision.

## Open points

- **O1.** How many retries should the policy client make after the initial call? The platform team needs to choose
  the exact count for R3 and R4. The meeting notes describe it as “a few.”
- **O2.** Should the policy client retry every call that ends without a policy decision, as R2 assumes, or only
  specific failures such as timeouts, connection errors, and HTTP 5xx responses? The platform team needs to define
  which failures qualify under R2, R3, and R4.
````

### Message to the user

The platform team approved the approach. ADR-0001 remains `Proposed` until the team resolves two questions.

- **ADR-0001 O1** How many retries should the policy client make after the initial call?
- **ADR-0001 O2** Should it retry every call that ends without a policy decision, or only specific failures? If only specific failures qualify, which ones?

Would you like a reading guide in `docs/adr/README.md` and a pointer to it in the repository’s agent instructions? The guide can require `Implements` and `Defers` trailers in commit messages and pull request descriptions for changes to the code it covers, or the team can opt out of that requirement.
