### File: docs/adr/0001-retry-policy-service-calls.md

````markdown
# Retry failed policy service calls before refusing requests

## Status

Proposed

## Context

The token-gate service checks each request's token before policy evaluation.
`internal/policyclient` calls the policy service over HTTP, and `internal/handler` maps its errors to responses.

The platform team approved the decision. The meeting notes leave details of the retry policy open.

## Decision

We will retry failed policy service calls, apply a timeout to each call, and refuse the request when the retries are exhausted.

### Terms

- **Policy service call**: one HTTP attempt to the policy service, including an initial attempt or a retry.
- **Failed policy service call**: a policy service call that meets the failure criteria to be settled in O2.

### Rules

#### Policy service calls

- **R1** (`policyclient`). When a policy service call fails, `internal/policyclient` retries it up to
  `<retry count>` times.
- **R2** (`policyclient`). `internal/policyclient` applies a 5-second timeout to each policy service call.

#### Request response

- **R3** (`policyclient`, `handler`). When the initial policy service call and all its retries fail,
  token-gate refuses the request with HTTP 503 and reason code `POLICY_UNAVAILABLE`.

## Consequences

Negative:

- Retries can increase request latency and add calls to the policy service (R1). They give a failed call further
  opportunities to succeed.

## Open points

- **O1.** How many retries follow the initial failed call? The platform team decides the value of `<retry count>`
  in R1.
- **O2.** Which outcomes count as a failed policy service call for R1 and R3? The platform team decides which
  transport errors, timeouts, and HTTP responses qualify.
- **O3.** Should retries occur immediately or use a delay or backoff? If they use a delay, the platform team decides
  its policy. This affects R1.
- **O4.** Which parts of the HTTP call does the 5-second timeout cover, including reading the response body?
  The platform team decides the scope of R2.
````

### Message to the user

The platform team approved the decision, but ADR-0001 remains Proposed until the retry count, failure criteria, retry timing, and timeout scope are settled.

Would you like to add a reading guide for the ADRs? It would commit changes to the mapped code paths to include `Implements` and `Defers` trailers in commit messages and pull request descriptions when applicable.
