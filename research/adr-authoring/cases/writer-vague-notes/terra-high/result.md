### File: docs/adr/0001-retry-policy-service-failures.md

````markdown
# Retry policy service failures and refuse requests when retries fail

## Status

Proposed

## Context

`example/token-gate` checks each request's token before policy evaluation.
`internal/policyclient` calls the policy service over HTTP, and `internal/handler`
turns its errors into responses.

The platform team approved the decision in the meeting notes.

## Decision

We will retry failed policy service calls, apply a timeout to each call, and
refuse the request when all retries fail.

### Terms

- **Policy service call**: one HTTP attempt to obtain a policy evaluation,
  including the initial attempt or a retry.
- **Failed policy service call**: a policy service call that ends with a
  transport error, a timeout, or an HTTP error response. The failure cases
  remain subject to O2.
- **Retry**: a policy service call made after a failed call for the same
  request.

### Rules

#### Policy service calls

- **R1** (`policy client`). When a policy service call fails,
  `internal/policyclient` retries it up to <retry count> times.
- **R2** (`policy client`). `internal/policyclient` applies a timeout of
  5 seconds to each policy service call.

#### Request response

- **R3** (`policy client`, `handler`). When the initial policy service call
  and all retries fail, the service refuses the request with HTTP 503 and
  reason code `POLICY_UNAVAILABLE`.

### Confirmation

- **R1**: Test with a policy service stub that fails each call. Check the
  number of retries against the value settled in O1.
- **R2**: Test a policy service call that does not complete and check that
  it times out after 5 seconds.
- **R3**: Test a request for which the initial call and all retries fail.
  Check the HTTP status and reason code in the response.

## Consequences

Positive:

- Retrying gives a failed policy service call another chance to succeed.

Negative:

- Retries can increase request latency before the service returns a refusal
  (R1, R2, R3).

## Open points

- **O1.** How many retries should `internal/policyclient` make after the
  initial failure? The platform team decides the count. This affects R1
  and R3.
- **O2.** Which failures should trigger retries: transport errors and
  timeouts only, or HTTP error responses as well? The draft assumes all
  three. The platform team decides. This affects R1 and R3.
````

### Message to the user

The record remains Proposed until the platform team resolves the retry count and the failure cases that trigger retries.

How many retries should follow the initial failure? Should retries cover HTTP error responses as well as transport errors and timeouts?

Would the team like an ADR reading guide? By default, adding one commits changes under its mapped code paths to include `Implements` and `Defers` trailers in commit messages and pull request descriptions. The team can adopt the guide without those trailers instead.
