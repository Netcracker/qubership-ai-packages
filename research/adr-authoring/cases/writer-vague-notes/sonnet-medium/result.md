### File: docs/adr/0001-retry-failed-policy-calls-then-refuse-with-503.md

````markdown
# Retry a failed policy service call, then refuse the request with 503 and `POLICY_UNAVAILABLE`

## Status

Proposed

### Owner

`<owner: not settled yet>`

### Participants and approvers

- Platform team, `<account>`: approves R1 to R3.

## Context

token-gate checks the token of each request before policy evaluation. `internal/policyclient` calls the policy service
over HTTP, and `internal/handler` turns the errors of `internal/policyclient` into responses. The policy service can
fail to answer a call.

## Decision

We will time out each call to the policy service after 5 seconds, retry a failed call, and refuse the request with HTTP
503 and the reason code `POLICY_UNAVAILABLE` when every call has failed.

### Terms

- **call**: one HTTP request from `internal/policyclient` to the policy service. A retry is a call of its own.
- **failed call**: a call that ends with a transport error, or that gets no response within the timeout of R1.
  Whether a response with an error status is also a failed call is open (O2).
- **retry count**: the number of calls made after the first call for one request. O1 asks for its value.

### Rules

#### Calls to the policy service

- **R1** (`policyclient`). A call that gets no response 5 seconds after it starts is a failed call.
- **R2** (`policyclient`). After a failed call, `policyclient` makes another call for the same request, up to
  `<retry count>` times, and makes no further call after the first call that is not a failed call.

#### Refusing the request

- **R3** (`handler`). When the first call for a request and all `<retry count>` retries have failed, `handler` refuses
  the request with HTTP status 503 and the reason code `POLICY_UNAVAILABLE`.

### Justification

R1 and R2 together bound the time `policyclient` spends on one request to the timeout of R1 times one more than the
retry count. R3 gives the caller a distinct answer for a policy service that cannot be reached, so the caller can tell
it from a refusal by policy evaluation.

### Alternatives considered

- **A1. Refuse the request after the first failed call.** Rejected by R2: the meeting decided to retry before giving
  up.

## Consequences

Negative:

- A request can wait up to 5 seconds times one more than the retry count before it gets the 503 of R3.
- While the policy service fails every call, every request that reaches it is refused (R3).

## Open points

- **O1.** What is the retry count? The meeting said "a few". The platform team decides. It affects R2 and R3.
- **O2.** Does a response with an error status, such as HTTP 500, count as a failed call? The record assumes that only
  a transport error or a timeout does. The platform team decides. It affects R2 and R3.
- **O3.** Where does the response carry the reason code `POLICY_UNAVAILABLE`: a field of the body, a header, or both?
  The platform team decides. It affects R3.
````

### Message to the user

I wrote one record, `docs/adr/0001-retry-failed-policy-calls-then-refuse-with-503.md`, with status `Proposed`. There were no existing records, so it uses the default directory, numbering, and the whole template.

Questions that block `Accepted`:

1. **Owner.** Who owns the record? The Owner field holds the placeholder `<owner: not settled yet>`. Please give a GitHub account. Please also give the platform team's account for **Participants and approvers**.
2. **Retry count (O1).** The notes say "a few". I did not invent a number, so R2 and R3 carry `<retry count>`.
3. **What counts as a failed call (O2).** The notes say "fails". I assumed that a transport error or a timeout counts and that an error status such as HTTP 500 does not. Is that right?
4. **Reason code location (O3).** Does the response carry `POLICY_UNAVAILABLE` in a body field, in a header, or in both?

I also made these choices:

- I read "times out after 5 seconds" as a limit on each call, not on all retries together.
- The notes give no reasons or rejected options. The Justification only states what follows from the rules. A1 (refuse after the first failure) is inferred from "we retry". Please correct it or add the real reasons.
- **Confirmation** is left out because no test exists yet. Add entries as tests land.
- I did not add a reading guide (`docs/adr/README.md`) or an `AGENTS.md` paragraph. A guide commits the team to ending every commit message and pull request description with the `Implements` and `Defers` trailers for code under the paths it maps. Do you want one? If so, I need the layer-to-path map. I assumed `policyclient` is `internal/policyclient` and `handler` is `internal/handler`.
