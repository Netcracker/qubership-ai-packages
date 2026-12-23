### File: docs/adr/0001-retry-policy-calls-and-refuse-with-503.md

````markdown
# Retry failed policy calls, then refuse the request with 503 `POLICY_UNAVAILABLE`

## Status

Proposed

## Context

token-gate checks the token of each request before policy evaluation. `internal/policyclient` calls the policy service
over HTTP, and `internal/handler` turns the errors of `internal/policyclient` into responses.

## Decision

We will bound each call to the policy service with a timeout and retry a failed call. When every attempt has failed, we
will refuse the request with HTTP 503 and the reason code `POLICY_UNAVAILABLE`.

### Terms

- **policy call**: one HTTP request that `internal/policyclient` sends to the policy service. A retry is a new policy
  call.
- **failed policy call**: a policy call that times out (R1), ends without an HTTP response, or receives a response with
  a 5xx status. O1 asks whether this extent is right.
- **attempt**: the first policy call for a request, or a retry of it.

### Rules

#### Policy calls

- **R1** (`internal/policyclient`). A policy call that has no response after 5 seconds is cancelled and counts as a
  failed policy call.
- **R2** (`internal/policyclient`). After a failed policy call, `internal/policyclient` retries it, up to
  `<retry count>` retries per request. A policy call that is not a failed policy call is not retried. O1 and O2 ask for
  the extent of a failed policy call and for the retry count.

#### Refusal

- **R3** (`internal/policyclient`, `internal/handler`). When every attempt for a request is a failed policy call, the
  request is refused with HTTP 503 and the reason code `POLICY_UNAVAILABLE`. O3 asks where the response carries the
  reason code.

### Justification

R1 bounds the time of each attempt, and R2 bounds the number of attempts, so the wait before R3 refuses the request is
finite. The meeting notes record no further reasons.

## Consequences

Positive:

- A caller that receives `POLICY_UNAVAILABLE` can tell a policy outage from every other refusal.

Negative:

- A request can wait up to `(<retry count> + 1) × 5 seconds` before R3 refuses it, plus any delay between attempts (O2).
  This is the cost of retrying inside the request.
- While the policy service is unavailable, token-gate refuses every request that needs a policy decision (R3). The
  notes record no fallback decision.

## Open points

- **O1.** Which outcomes make a policy call a failed policy call? The record assumes a timeout, a call with no HTTP
  response, and a 5xx response, and assumes that a 4xx response is not retried. The platform team decides. This affects
  R2 and R3.
- **O2.** What is the retry count (`<retry count>`), and is there a delay between attempts? The notes say "a few
  times" and name no delay. The platform team decides. This affects R2 and the first cost under Negative.
- **O3.** Where does the 503 response carry `POLICY_UNAVAILABLE`, such as a field of the response body or a header?
  The platform team decides. This affects R3.
````

### Message to the user

I wrote the record as `docs/adr/0001-retry-policy-calls-and-refuse-with-503.md`. The repository has no records, so I used the default location, filename pattern, and the template.

The status is `Proposed`, not `Accepted`. The notes say the platform team approves, but three values are missing. Once they are filled in, set `Accepted` and add the Date heading.

- **O1, what counts as a failure:** I assumed a timeout, no HTTP response, or a 5xx response, and no retry on 4xx. Is that right?
- **O2, retry count and delay:** the notes say "a few times". I left `<retry count>` as a placeholder in R2 and did not invent a number. Is there a delay between retries?
- **O3, where the reason code goes:** is `POLICY_UNAVAILABLE` a field of the response body, a header, or something else?

The notes give no reasons for the choices, and they list no rejected alternatives. The Justification says only that the timeout and the retry count bound the wait. I left out Alternatives considered. If the team weighed other options, such as failing open or no retries, tell me and I will add them.

I did not add **Owner** or **Participants and approvers**, because the repository has no records that use those fields. Tell me if you want the platform team recorded as the approver, and give me the account name.

Do you want a reading guide in `docs/adr/README.md`? It would map the layers (`internal/policyclient`, `internal/handler`) and would commit the team to ending every commit message and pull request description for code under those paths with `Implements:` and `Defers:` trailers. I did not add it, because that commitment needs your agreement. If you agree, I will also add a short paragraph about the guide to your agent instructions.

I wrote no Confirmation section, because I know of no test that checks these rules yet. Add one when a test exists.
