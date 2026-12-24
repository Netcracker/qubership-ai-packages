## Request 1

### File: docs/adr/0005-publish-security-hotfixes-immediately.md

````markdown
# Publish security hotfixes immediately, including on weekends

## Status

Proposed

### Related ADRs

- [ADR-0004: Let a tag rest for 48 hours before it is published](0004-release-cooldown.md)
- [example/org-release-standards ADR-0005: Keep weekends free of releases](https://github.com/example/org-release-standards/blob/HEAD/docs/adr/0005-quiet-weekends.md)

## Context

In November, a fix for a leaked signing key was ready on Friday evening. The attack started on Saturday.
The team published the fix on Monday.

## Decision

We will publish security hotfixes as soon as a client requests publication, regardless of the age of the tag
or the day of the week.

### Terms

- **Security hotfix**: a release whose pull request has the label `security-hotfix`.

### Rules

#### Configuration

- **R1** (`policy`). `.release-bot.yaml` sets `hotfix_bypass: true` for new installations and for existing
  installations on upgrade.

#### Publication

- **R2** (`publish`). When a client requests publication of a security hotfix, the bot publishes the tag
  immediately, even during the cooldown or on a Saturday or Sunday.

#### HTTP response

- **R3** (`api`). When a client sends `POST /publish` for a security hotfix, the API returns HTTP 202.

### Justification

The delay in November gave attackers time to use the leaked key before the fix reached users. Immediate
publication removes both sources of delay (R2).

### Alternatives considered

- **A1. Shorten the cooldown for security hotfixes to 4 hours.** The November attack took less than 4 hours.
  Even that shorter wait could outlast an attack (R2).

## Consequences

Negative:

- Existing installations enable the bypass on upgrade (R1). A security hotfix can reach users before the
  library team has time to catch a mistake or while few people are on duty (R2).
- Four teams have scripts that wait and retry when `POST /publish` returns HTTP 409. For security hotfixes
  that used to trigger a retry, those scripts receive HTTP 202 and skip the retry (R3).

Follow-ups:

- Ask the release managers to replace example/org-release-standards ADR-0005 R3 with a rule that exempts
  security hotfixes under example/release-bot ADR-0005 R2. The exception holds only while
  example/release-bot ADR-0005 R2 binds the change.
````

### Message to the user

I propose a separate ADR-0006 for the 48-hour cooldown. It would replace ADR-0004 R1 in full, keep `cooldown_hours: 48`, and exempt security hotfixes only while ADR-0005 R2 binds the change. Do you want me to draft that record?

ADR-0004 stays `Accepted`. Until the replacement takes effect, ADR-0004 R1 governs every tag. Accept ADR-0005 and ADR-0006 together, then add the replacement link to ADR-0004.

The release managers also need to replace example/org-release-standards ADR-0005 R3 with a rule that exempts security hotfixes while example/release-bot ADR-0005 R2 binds. Until then, the two rules conflict on weekends. Under the reading guide, ADR-0005 R2 stays nonbinding while proposed. ADR-0005 R1 and ADR-0005 R3 bind now.

I assumed existing installations enable the bypass on upgrade. Should they enable it then, or should operators have to opt in?

Would you also like me to update `docs/adr/README.md` in this change? It needs the exception for proposed rules that conflict with accepted rules, instructions for reading replacement links, and examples and conditions for the two trailers.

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

### Alternatives considered

- **A1. Start the 24 hours when the order request arrives.** For a batch that takes 3 hours to process, the client
  would have only 21 hours after processing ends to retry with the same key (R2).
````

### File: docs/adr/0010-use-event-sourcing-for-the-order-book.md

````markdown
---
status: Rejected
---

# Use event sourcing for the order book

## Related ADRs

- [ADR-0003: Match orders by price and then by time](0003-match-by-price-and-time.md)
- [ADR-0006: Send each trade to the trader by mail](0006-send-trades-by-mail.md)
- [ADR-0009: Answer a repeated order request with the first answer](0009-idempotency-window.md)

## Context

The service keeps current orders in PostgreSQL tables. The exchange closes for 40 minutes each night.

In the trial, rebuilding the projections from the event journal took 5 hours.

## Decision

We proposed writing every change to an order to an event journal and computing the current order book from
that journal. We declined the proposal at the December 18 design meeting.

### Terms

- **Projection**: a table that a screen reads to display the order book.

### Rules

#### Event journal

- **R1** (`orders`). The service writes every change to an order to the event journal.
- **R2** (`orders`). The service computes the current order book from the event journal.

#### Projections

- **R3** (`orders`). Whenever the layout of a projection changes, the service rebuilds that projection from
  the event journal.

### Justification

A change to the layout of a projection would require a rebuild (R3). The trial rebuild exceeded the nightly
closure by 4 hours and 20 minutes. We would reconsider event sourcing if a rebuild took substantially less time.

## Open points

- **O1.** Should the service retain the event journal for 2 years or 10 years? @data-lead would decide.
  The retention period would determine how much history is available for R2 and R3.
````

### Message to the user

I clarified ADR-0009 R2 in place. The 24 hours start when processing ends. ADR-0009 remains `Proposed`.

ADR-0010 records the declined event sourcing proposal. Its rules bind nothing. The team would reconsider it if rebuilds became substantially faster. Journal retention remains open for @data-lead.

I used `orders` for the journal and projections because the supplied records give no separate layer names for them.
