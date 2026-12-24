### File: docs/adr/0001-retry-policy-service-failures.md

````markdown
# Retry policy service failures before refusing the request

## Status

Proposed

## Context

The token-gate service calls the policy service over HTTP before policy evaluation. The platform team approved the
decision recorded here.

## Decision

We will retry failed policy service calls, limit the duration of each call, and refuse the request when the retries
fail.

### Terms

- **Policy service call**: one HTTP attempt to the policy service, including an initial attempt or a retry.
- **Failed policy service call**: a policy service call that times out or has another outcome selected under O2.
- **Retry**: a policy service call made after a failed policy service call for the same incoming request.

### Rules

#### Policy service calls

- **R1** (`internal/policyclient`). When a policy service call fails, the policy client makes up to
  `<retry count>` retries for the same incoming request.
- **R2** (`internal/policyclient`). Each policy service call times out after 5 seconds.

#### Response after retries

- **R3** (`internal/policyclient`, `internal/handler`). When the initial policy service call and all retries for an
  incoming request fail, the service refuses the request with HTTP 503 and reason code `POLICY_UNAVAILABLE`.

## Consequences

Negative:

- Retries can increase request latency and policy service traffic (R1). They allow a later call to succeed after a
  failed call.

## Open points

- **O1.** How many retries follow the initial policy service call? The platform team decides the retry count for R1
  and R3.
- **O2.** Which outcomes count as failed policy service calls besides a timeout: transport errors, HTTP error
  responses, or both? The platform team decides the scope for R1 and R3.
````

### Message to the user

The platform team’s approval is recorded, but O1 and O2 block acceptance of the ADR.

- How many retries should follow the initial call?
- Which outcomes besides timeouts should trigger retries: transport errors, HTTP error responses, or both?
- What reasons and alternatives did the team consider when choosing this behavior?
- Should the repository add an ADR reading guide? It would require changes to mapped code to include `Implements` and `Defers` trailers in commit messages and pull request descriptions.
