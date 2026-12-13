### File: docs/adr/0001-retry-policy-service-calls-and-refuse-with-503.md

````markdown
# Retry a failed policy service call, and refuse the request with HTTP 503 when every retry has failed

## Status

Proposed

### Owner

`<owner: not settled>`

### Participants and approvers

- Platform team, `<account>`: approves R1 to R4.

## Context

token-gate checks the token of each request before policy evaluation. Policy evaluation runs in the policy service,
which `internal/policyclient` calls over HTTP. `internal/handler` turns the errors of `internal/policyclient` into
responses. A call to the policy service can fail, and the code needs one answer for how long a call may take, how often
it is tried again, and what the caller of token-gate receives when the policy service stays unavailable.

## Decision

We will time out each call to the policy service after 5 seconds and retry a failed call a limited number of times. When
the first call and every retry have failed, we will refuse the request with HTTP 503 and the reason code
`POLICY_UNAVAILABLE`.

### Terms

- **call**: one HTTP request that `internal/policyclient` sends to the policy service. A retry is a call.
- **failed call**: a call that ends in a timeout or in a transport error, such as a refused or reset connection. Any
  call that returns an HTTP response is not a failed call.
- **retry**: a call that `internal/policyclient` sends after a failed call, for the same incoming request. The first
  call is not a retry.
- **incoming request**: a request that token-gate receives and checks.

### Rules

#### Calls to the policy service

- **R1** (`policyclient`). A call times out after 5 seconds, and a timed-out call is a failed call.
- **R2** (`policyclient`). After a failed call, `internal/policyclient` sends a retry, up to `<retry count>` retries for
  one incoming request.
- **R3** (`policyclient`). Where the first call and every retry for one incoming request have failed,
  `internal/policyclient` returns an error to its caller that reports that every call failed.

#### Response to the caller

- **R4** (`handler`). Where `internal/policyclient` reports that every call failed, `internal/handler` refuses the
  incoming request with HTTP status 503 and the reason code `POLICY_UNAVAILABLE`.

### Implementation notes

Adds no requirement. Test R1 to R3 in `internal/policyclient` against a fake HTTP server that accepts a connection and
never answers, and against one that closes the connection. Test R4 in `internal/handler` with a stub of
`internal/policyclient` that returns the error of R3.

### Justification

A 5 second limit on each call bounds how long one attempt can hold an incoming request (R1). Retries let a request
survive a short failure of the policy service, such as a restart or a dropped connection (R2). The error of R3 gives
`internal/handler` one case to map without inspecting the individual failures. A 503 with a fixed reason code tells the
caller that the refusal comes from the unavailable policy service and not from its token (R4).

### Alternatives considered

- **A1. Allow the incoming request when every call has failed.** Rejected by R4: the request would pass without policy
  evaluation, which the token check is meant to precede.
- **A2. Return the first failure to the handler without a retry.** Rejected by R2: one short failure of the policy
  service would refuse every request that arrives during it.

## Consequences

Negative:

- One incoming request can wait up to (`<retry count>` + 1) × 5 seconds before it is refused (R1, R2).
- While the policy service is unavailable, token-gate refuses every incoming request, including requests that carry a
  valid token (R4).

## Open points

- **O1.** The meeting notes say "a few times" and give no number. What is `<retry count>`? The platform team decides.
  Affects R2 and the wait time under **Negative**.
- **O2.** Assumption: only a timeout or a transport error is a failed call, and every call that returns an HTTP
  response, whatever its status, is not. Should a response with a 5xx status also be a failed call? The platform team
  decides. Affects the term **failed call** and R2 to R4.
- **O3.** The notes do not say whether a retry waits before it is sent. Is a delay between calls wanted, and how long?
  The platform team decides. Affects R2.
- **O4.** The notes do not say where `POLICY_UNAVAILABLE` appears in the 503 response, such as a field in the body or a
  header. Where does a client read it? The platform team decides. Affects R4.
````

### Message to the user

I wrote one record, `docs/adr/0001-retry-policy-service-calls-and-refuse-with-503.md`, with status `Proposed`. The repository has no records, so I used the default directory, filename pattern, and the whole template.

**Questions for you**

- **Owner.** The notes leave the owner open, so the Owner field holds the placeholder `<owner: not settled>`. Who is the owner? Please also give the GitHub account of the platform team approver, which replaces `<account>`.
- **Retry count (O1).** The notes say "a few times". I did not invent a number, so R2 carries `<retry count>`. The record cannot become `Accepted` until the platform team gives one.
- **Failed call (O2).** I assumed that only a timeout or a transport error counts as a failed call. Does a 5xx response from the policy service count too?
- **Retry delay (O3).** Should a retry wait before it is sent, and for how long? The notes are silent, so I wrote no rule for it.
- **Reason code location (O4).** Where does `POLICY_UNAVAILABLE` appear in the 503 response, for example in the body or in a header?
- **Reading guide.** I did not add a guide to a `README.md` or an agent instructions paragraph. A guide commits the team to ending every commit message and pull request description that touches code under the mapped paths with `Implements:` and `Defers:` trailers. Do you want it? If so, I will map `internal/policyclient` to the `policyclient` layer and `internal/handler` to the `handler` layer, and add the paragraph to your agent instructions. Until then, the layer tags in the rules use those two component names.

**What I did and left out**

- **Confirmation section.** I left it out because no check exists yet. Add an entry for each rule when its test lands. The Implementation notes suggest the tests.
- **Date heading.** It is absent until the record is accepted.
- **Alternatives.** A1 and A2 are my inference from the decision, since the notes name no rejected design. Please confirm that the team considered them or strike them.
- **Consequences.** The negative consequences are derived from R1, R2, and R4. They are not in the notes.
