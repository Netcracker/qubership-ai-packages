## Request 1

### File: docs/adr/0005-publish-security-hotfixes-immediately.md

````markdown
# Publish security hotfixes immediately

## Status

Proposed

### Related ADRs

- [ADR-0004: Let a tag rest for 48 hours before it is published](0004-release-cooldown.md)
- [example/org-release-standards ADR-0005: Keep weekends free of releases](https://github.com/example/org-release-standards/blob/HEAD/docs/adr/0005-quiet-weekends.md)

## Context

In November, a fix for a leaked signing key was ready on Friday evening. The attack started on Saturday. The fix went
out on Monday.

## Decision

We will publish security hotfixes immediately, including on weekends.

### Terms

- **Security hotfix**: a release whose pull request has the `security-hotfix` label.

### Rules

#### Configuration

- **R1** (`policy`). For new and upgraded installations, `.release-bot.yaml` sets `hotfix_bypass: true`.

#### Publication

- **R2** (`publish`). When a client requests publication of a security hotfix, the bot publishes the tag immediately.
  The bot skips the cooldown of ADR-0004 R1 and the weekend ban of example/org-release-standards ADR-0005 R3.

#### HTTP response

- **R3** (`api`). When `POST /publish` accepts a request to publish a security hotfix, it returns HTTP 202, even if
  the tag is still within the cooldown or the request arrives on a weekend.

### Justification

The delay in November left users exposed when the attack began. Skipping both waits lets the bot publish a fix as soon
as a client requests it (R2).

### Alternatives considered

- **A1. Shorten the cooldown for security hotfixes to 4 hours.** R2 rules out this wait. The November attack took
  less than 4 hours.

## Consequences

Negative:

- Existing installations enable the bypass on upgrade (R1). A security hotfix can go out before the library team
  catches a mistake or while few people are on duty. The team accepts that risk to get the fix to users sooner (R2).
- Four teams have scripts that wait and retry on HTTP 409. For a security hotfix that would have had to wait, those
  scripts get HTTP 202 and skip the retry (R3).

Follow-ups:

- Ask the release managers to replace example/org-release-standards ADR-0005 R3 with a rule that exempts security
  hotfixes from the weekend ban while R2 binds.
````

### Message to the user

I drafted ADR-0005 as `Proposed`. The immediate publication rule conflicts with both the local cooldown and the organization’s weekend ban.

Would you like me to draft a separate ADR-0006 for the normal 48-hour cooldown? It would replace ADR-0004 R1 in full and exempt security hotfixes only while ADR-0005 R2 binds. The team would need to accept both new records together and add a backlink to ADR-0004. Until then, ADR-0004 R1 governs every tag.

The release managers need to replace example/org-release-standards ADR-0005 R3 in their repository. The weekend conflict persists until that replacement takes effect.

I propose updating `docs/adr/README.md` in the same change to cover the exceptions to binding `Proposed` rules, how to read `Related ADRs` and identify replaced rules, and when and how to use the `Implements` and `Defers` trailers.

## Request 2

### File: docs/adr/0009-idempotency-window.md

````markdown
---
status: Proposed
---

# Answer a repeated order request with the first answer

## Context

A trader's client sends an order again when the connection breaks before the answer arrives. The book then held the
order twice.

A request with a large batch of orders can take 3 hours to process.

## Decision

We will store the idempotency key of each order request with its answer, and answer a repeated request from there.

### Rules

#### Repeated requests

- **R1** (`orders`). An order request whose idempotency key is stored gets the stored answer, and enters no order.
- **R2** (`orders`). The service stores each order request's idempotency key for 24 hours from the time it finishes
  processing that request.

### Justification

Counting from arrival would leave only 21 hours for retries after a batch that takes 3 hours to process. Counting
from completion gives the client the full 24 hours after processing ends (R2).
````

### File: docs/adr/0010-event-sourcing-for-the-order-book.md

````markdown
---
status: Rejected
---

# Build the current order book from an event journal

## Related ADRs

- [ADR-0003: Match orders by price and then by time](0003-match-by-price-and-time.md)
- [ADR-0006: Send each trade to the trader by mail](0006-send-trades-by-mail.md)
- [ADR-0009: Answer a repeated order request with the first answer](0009-idempotency-window.md)

## Context

The service keeps current orders in PostgreSQL tables. The exchange closes for 40 minutes each night.

## Decision

We declined the proposal to use event sourcing for the order book at the design meeting on December 18, 2026.

### Terms

- **Projection**: a table that the screens read to display the current order book.

### Rules

#### Event journal

- **R1** (`orders`). The service records every change to an order in the event journal.
- **R2** (`orders`). The service keeps each event in the journal for `<retention period>`.

#### Projections

- **R3** (`orders`). The service computes the current order book from the event journal.
- **R4** (`orders`). Whenever the layout of a projection changes, the service rebuilds that projection from the
  event journal.

### Justification

In the trial, one rebuild took 5 hours. A rebuild that long would run 4 hours and 20 minutes past the exchange's
reopening if it started at closing time. The team declined the proposal because a layout change would require a
rebuild (R4) that could take far longer than the nightly closure.

The team would reconsider event sourcing if rebuilds became substantially faster.

## Open points

- **O1.** Should the service keep journal events for 2 years or 10 years? @data-lead decides the retention period
  in R2.
````

### Message to the user

I clarified ADR-0009 R2 in place. The 24 hours start when the service finishes processing the request. ADR-0009 remains `Proposed`.

ADR-0010 records the rejected event-sourcing proposal. Its rules bind no changes. The team would reconsider if rebuilds became substantially faster. The choice between 2 and 10 years of journal retention remains open for @data-lead.
