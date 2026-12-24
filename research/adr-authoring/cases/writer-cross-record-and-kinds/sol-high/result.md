## Request 1

### File: docs/adr/0005-publish-security-hotfixes-immediately.md

````markdown
# Publish security hotfixes immediately and return HTTP 202

## Status

Proposed

### Related ADRs

- [ADR-0004: Let a tag rest for 48 hours before it is published](0004-release-cooldown.md): ADR-0005 R2 exempts
  security hotfixes from ADR-0004 R1. A separate cooldown record must replace ADR-0004 R1.
- [example/org-release-standards ADR-0005: Keep weekends free of releases](https://github.com/example/org-release-standards/blob/main/docs/adr/0005-quiet-weekends.md):
  ADR-0005 R2 exempts security hotfixes from example/org-release-standards ADR-0005 R3.

## Context

In November, a fix for a leaked signing key was ready on Friday evening. The attack started on Saturday.
The team published the fix on Monday.

## Decision

We will publish security hotfixes immediately, including on weekends, and return HTTP 202 to clients that request
publication.

### Terms

- **Security hotfix**: a release whose pull request has the label `security-hotfix`.

### Rules

#### Configuration

- **R1** (`policy`). The repository's `.release-bot.yaml` sets `hotfix_bypass: true`. On upgrade, existing
  installations get the same setting.

#### Publication

- **R2** (`publish`). When a client requests publication of a security hotfix, the bot publishes it immediately
  regardless of the tag's age or the day of the week.

#### HTTP response

- **R3** (`api`). For a `POST /publish` request to publish a security hotfix, the API returns HTTP 202 even when
  the tag is still in its cooldown or the request arrives on a weekend.

### Justification

The delay in November left users exposed when the attack began. Publishing immediately removes both sources of
delay (R1, R2). HTTP 202 tells clients that the bot accepted the request, so they can stop retrying (R3).

### Alternatives considered

- **A1. Shorten the cooldown for security hotfixes to 4 hours.** R2 rules this out. The attack in November took
  less than 4 hours.

## Consequences

Negative:

- Four teams have scripts that wait and retry after HTTP 409. For security hotfixes that previously returned
  HTTP 409, those scripts now receive HTTP 202 and skip the retry (R3).
- A broken security hotfix published on a weekend may go unfixed until Monday because few people are on duty.
  We accept that risk to get a fix to users sooner (R2).

Follow-ups:

- Accept the separate cooldown record together with this record. When both are accepted, add links to both under
  **Related ADRs** in ADR-0004 and identify the rule that replaces ADR-0004 R1 and the exception in ADR-0005 R2.
- Ask the release managers to replace example/org-release-standards ADR-0005 R3 with a rule that exempts security
  hotfixes published by `example/release-bot` under ADR-0005 R2.
````

### Message to the user

**ADR-0005 is proposed.** I treated `hotfix_bypass: true` as a configuration requirement for new and existing installations. The four teams whose scripts retry on HTTP 409 will receive HTTP 202 for security hotfixes.

May I draft **ADR-0006** for the normal cooldown? It would replace ADR-0004 R1 in full, keep the 48-hour cooldown, and point to ADR-0005 R2 for the security hotfix exception. The exception would hold only while ADR-0005 R2 binds the change. Both records need acceptance together. ADR-0004 stays accepted and gains the backlinks then.

**The weekend conflict also needs a decision from the release managers.** ADR-0005 R2 conflicts with example/org-release-standards ADR-0005 R3 until they replace that rule with one that exempts this bot’s security hotfixes. Under the current guide, ADR-0005 R1 and ADR-0005 R3 bind while proposed. The publication exception in ADR-0005 R2 waits for acceptance. Until then, the existing restrictions apply in full.

May I update `docs/adr/README.md` in the same change? I’d add **Related ADRs** to the reading list, explain precedence for proposed and replaced rules, complete the citation and trailer examples and conditions, and link directly to **Checking a change**.

## Request 2

### File: docs/adr/0009-idempotency-window.md

````markdown
---
status: Proposed
---

# Answer a repeated order request with the first answer

## Context

A trader's client sent an order again when the connection broke before the first answer arrived. The book then
held the order twice.

A request with a large batch of orders can take 3 hours to process. At the December 18 design meeting, two
participants differed on when the retention period started.

## Decision

We will store each order request's idempotency key with its answer and return the stored answer on a repeat
request. We will count the retention period from the end of processing.

### Rules

#### Repeated requests

- **R1** (`orders`). When an order request has a stored idempotency key, the service returns the stored answer
  and enters no order.
- **R2** (`orders`). The service stores each order request's idempotency key for 24 hours from the time it
  finishes processing that request.

### Alternatives considered

- **A1. Start the 24 hours when the request arrives.** R2 rules this out. For a batch that takes 3 hours to
  process, the client would have only 21 hours after processing ends to retry with the same key.
````

### File: docs/adr/0010-event-sourcing-for-the-order-book.md

````markdown
---
status: Rejected
---

# Build the current order book from an event journal

## Context

The service keeps current orders in PostgreSQL tables. At the December 18 design meeting, we considered event
sourcing for the order book.

The exchange closes for 40 minutes each night. In the trial, one projection rebuild took 5 hours.

### Goals

- **G1**. Fit a projection rebuild within the nightly closure.

## Decision

We declined the proposal to write every change to an order to an event journal and compute the current order
book from that journal.

### Terms

- **Projection**: a table that the screens read to display the current order book, built from the event journal.

### Justification

Under the proposal, each change to a projection's layout would require a rebuild from the journal. The trial
rebuild exceeded the nightly closure by 4 hours and 20 minutes (G1).

We would reconsider event sourcing if a trial showed a substantially faster rebuild.

## Open points

- **O1.** Would the event journal need to be kept for 2 years or 10 years? `@data-lead` would decide the retention
  period if we revisit the proposal. This question affects no binding rule.
````

### Message to the user

I clarified **ADR-0009 R2** in place and kept the record `Proposed`. **ADR-0010** records the rejected event sourcing proposal, the trial result, and the condition for reconsidering it. Journal retention remains open for `@data-lead`.

Who should check the rewrite against the original, a colleague or me? I checked it myself for this draft.

| Original fact or decision | Where it appears |
| --- | --- |
| The connection broke before the first answer arrived, the client retried, and the book held the order twice. | Restated in Context. |
| The service stores the key with its answer and uses that answer on a repeat request. | Preserved in Decision. |
| A stored key prevents a second order. | Preserved in ADR-0009 R1. |
| The service stores the key for 24 hours. | Preserved in ADR-0009 R2, with the start time clarified from the meeting notes. |

The supplied records show no other rule or citation that needs an update. I couldn’t check code comments or other documentation without a checkout.
