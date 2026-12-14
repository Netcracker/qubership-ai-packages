### File: docs/adr/0001-retry-policy-service-calls-and-refuse-with-503.md

````markdown
# Retry failed calls to the policy service, and refuse the request with 503 when every attempt fails

## Status

Proposed

### Owner

<owner: not settled>

### Participants and approvers

- Platform team, `<account>`: approves the decision and R1 to R3.

## Context

`token-gate` checks the token of each request before policy evaluation. Policy evaluation needs a call to the policy
service over HTTP, made by `internal/policyclient`. `internal/handler` turns the errors of that client into responses.
When the call fails, the request has no policy result.

## Decision

We will retry a failed call to the policy service, give each call a timeout of 5 seconds, and refuse the request with
HTTP 503 and the reason code `POLICY_UNAVAILABLE` when every attempt has failed.

### Terms

- **attempt**: one HTTP call from `internal/policyclient` to the policy service.
- **failed attempt**: an attempt that ends with a transport error, or that R2 times out. O2 asks whether an attempt that
  receives an HTTP error status is also a failed attempt.
- **retry**: an attempt made after a failed attempt for the same request.

### Rules

#### Calls to the policy service

- **R1** (`policyclient`). After a failed attempt, the policy client makes a retry, up to `<retry count>` retries for
  one request.
- **R2** (`policyclient`). The policy client times out each attempt after 5 seconds, counted from the start of that
  attempt.

#### Result when the policy service stays unavailable

- **R3** (`handler`). When the first attempt for a request and all of its retries are failed attempts, the handler
  refuses the request with HTTP status 503 and the reason code `POLICY_UNAVAILABLE`.

### Justification

A failed attempt often does not mean the policy service is down, so retries let a request survive a short failure (R1).
The timeout bounds how long one attempt can hold a request (R2). A fixed status and reason code let a caller tell an
unavailable policy service from a policy decision (R3).

### Alternatives considered

- **A1. Allow the request when every attempt has failed.** Rejected by R3: a request without a policy result must not
  pass.

## Consequences

Positive:

- A caller that receives `POLICY_UNAVAILABLE` knows that no policy decision was made.

Negative:

- A request waits up to 5 seconds for each of the `<retry count>` + 1 attempts before the handler refuses it (R1, R2).
- While the policy service is unavailable, the handler refuses every request that needs a policy result (R3).

## Open points

- **O1.** The number of retries is not settled: "a few" in the meeting notes. The platform team decides. It also needs to
  say whether the count is retries after the first attempt or the total number of attempts. Affects R1 and R3.
- **O2.** The notes do not say whether an HTTP error status from the policy service, such as a 5xx response, is a failed
  attempt that gets a retry, or whether only a transport error or a timeout is. The platform team decides. Affects R1
  and R3.
````

### Message to the user

I wrote the record as `Proposed`. It can't be `Accepted` while O1 and O2 are open and the owner is unset.

Questions:

1. **Owner:** who owns the record? The Owner field holds the placeholder `<owner: not settled>`.
2. **Approver:** what is the GitHub account of the platform team approver? The field holds `<account>`.
3. **Retry count (O1):** how many retries? The notes say "a few", so R1 has the placeholder `<retry count>`. Is the count retries after the first attempt or the total number of attempts?
4. **Failed attempt (O2):** is an HTTP error status from the policy service, such as a 5xx response, a failed attempt that gets a retry? I assumed only a transport error or a timeout counts. The 4xx case needs an answer too.
5. **Reading guide:** this repository has no records and no `README.md` that describes them, so I did not add a reading guide. The guide commits the team to ending the commit message and pull request description of every change under the mapped paths with `Implements:` and `Defers:` trailers. It also needs a paragraph in the agent instructions. Do you want it? Until then the rule tags (`policyclient`, `handler`) are component names, not names from a guide.

Other points:

- The notes give no reasons and no rejected options. The Justification, Consequences, and A1 (allow the request when every attempt fails) are my inferences from the three decisions. Please confirm or correct them.
- **Confirmation** and **Implementation notes** are left out. No test or check for these rules exists yet, so I did not name one. Add the entries when the tests land.
- The notes do not say where the reason code appears in the 503 response, for example a body field or a header. R3 only requires that the response carries it. If callers depend on the location, tell me and I will add it to R3.
- The notes do not say whether there is a delay between retries. I treated that as an implementer's choice, with no rule.
- The file is `docs/adr/0001-retry-policy-service-calls-and-refuse-with-503.md`, the default location for a repository without records.
