### File: docs/adr/0001-retry-failed-policy-calls-and-refuse-with-503.md

````markdown
# Retry a failed policy call, then refuse the request with 503 and `POLICY_UNAVAILABLE`

## Status

Proposed

### Owner

TBD

### Participants and approvers

- Platform team, `<account>`: approves R1 to R4.

## Context

`token-gate` checks the token of each request before policy evaluation. `internal/policyclient` calls the policy
service over HTTP, and `internal/handler` turns the errors of `internal/policyclient` into responses. The repository has
no earlier decision record, so this record is the first.

## Decision

We will bound each call to the policy service at 5 seconds and retry a failed call. When every attempt has failed, we
will refuse the request with HTTP 503 and the reason code `POLICY_UNAVAILABLE`.

### Terms

- **attempt**: one HTTP request from `internal/policyclient` to the policy service.
- **retry**: an attempt that `internal/policyclient` makes after an earlier attempt for the same request failed.
- **failed attempt**: an attempt that ends with a transport error, with no complete response within the time R1 sets, or
  with an HTTP response whose status is 500 or above.

### Rules

#### Calls to the policy service

- **R1** (`policyclient`). `internal/policyclient` ends an attempt as a failed attempt when 5 seconds have passed since
  the attempt began and the attempt has not received a complete response.
- **R2** (`policyclient`). After a failed attempt, `internal/policyclient` makes a retry, until the first attempt and
  the retries together have made `<retry count>` retries or one attempt has not failed.
- **R3** (`policyclient`). When the first attempt and every retry for a request have failed, `internal/policyclient`
  returns an error to its caller.

#### Refusing the request

- **R4** (`handler`). When `internal/policyclient` returns the error that R3 describes, `internal/handler` refuses the
  request with HTTP status 503 and the reason code `POLICY_UNAVAILABLE`.

### Justification

A retry rides out a failure of the policy service that lasts less than one attempt (R2). The 5-second limit keeps one
slow attempt from holding the request open without end (R1). Refusing the request when the policy service cannot be
reached means that no request passes without a policy decision (R3, R4). Status 503 and a fixed reason code let a
client tell this refusal from a refusal by policy (R4).

### Alternatives considered

- **A1. Let the request through when every attempt has failed.** Rejected by R4: the request is refused, so it never
  reaches policy evaluation without a decision.

## Consequences

Negative:

- A request can wait for `<retry count>` retries plus the first attempt, each up to 5 seconds, before the client gets
  the 503 (R1, R2).
- While the policy service is down, every request is refused, including requests whose token is valid (R4).

## Open points

- **O1.** How many retries does R2 allow? The notes say "a few times" without a number. The platform team decides. It
  affects R2 and the wait named under Consequences.
- **O2.** Which outcomes count as a failed attempt? The record assumes a transport error, a timeout, and any response
  with status 500 or above, and no response with a status below 500. The alternative is to count every non-2xx response,
  or only transport errors and timeouts. The platform team decides. It affects R2, R3, and R4.
- **O3.** Where does the response carry `POLICY_UNAVAILABLE`: in a field of the body, in a header, or elsewhere? The
  platform team decides. It affects R4.
- **O4.** Does the client wait between retries, and for how long? The notes name no delay, so R2 leaves it to the
  implementer. The platform team decides whether a rule is needed. It affects R2.
````

### Message to the user

I wrote the record as `Proposed`. It cannot be `Accepted` while the open points below stand.

Questions:

1. **Owner.** The notes say who owns the record is not settled, so the Owner field reads `TBD`. Who is the owner (a GitHub account)? What is the platform team's account for the approver line, which now holds `<account>`?
2. **Retry count (O1).** The notes say "a few times". R2 holds the placeholder `<retry count>` because I did not want to invent a number. What is the count?
3. **Failed attempt (O2).** I assumed that a transport error, a timeout, and an HTTP status of 500 or above are failures, and that a status below 500 is not. Is that right?
4. **Reason code placement (O3).** Does `POLICY_UNAVAILABLE` go in the response body, a header, or elsewhere?
5. **Delay between retries (O4).** Should the record fix one? As written, R2 leaves it to the implementer.
6. **Reading guide.** The repository has no `README.md` that describes records, so I did not add one. A guide would commit the team to ending every commit message and pull request description for code under the mapped paths with `Implements:` and `Defers:` trailers. Do you want me to add a guide and the matching paragraph in the agent instructions? Without one, the record still carries numbered rules, and no change owes the trailers.

Notes:

- I could not read the code. I tagged R1 to R3 with `policyclient` and R4 with `handler` because of what the repository facts say about those packages. Please check the tags.
- A1 (letting the request through) is my inference from "the request is refused". The notes do not say the team discussed it. Remove it if it was not considered.
- **Confirmation** and **Implementation notes** are left out because no check exists yet and the notes name none. A test of each rule can be added to **Confirmation** when it lands.
