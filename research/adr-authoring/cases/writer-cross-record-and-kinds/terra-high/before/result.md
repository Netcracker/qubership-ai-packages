## Request 1

### File: docs/adr/0005-publish-security-hotfixes-at-once.md

````markdown
# Publish security hotfixes at once

## Status

Proposed

### Related ADRs

- [ADR-0004: Let a tag rest for 48 hours before it is published](0004-release-cooldown.md)

## Context

In November, a fix for a leaked signing key was ready on Friday evening and was released on Monday. The attack started
on Saturday.

## Decision

We will publish security hotfixes at once, without waiting for the cooldown or the weekend release ban.

### Terms

- **Security hotfix**: a release whose pull request has the `security-hotfix` label.

### Rules

#### Publication

- **R1** (`publish`). The bot publishes a security hotfix without waiting for the cooldown or for a weekend to end.
- **R2** (`policy`). `.release-bot.yaml` sets `hotfix_bypass` to `true`, including on upgrade of an existing
  installation.

#### API

- **R3** (`api`). For a `POST /publish` request for a security hotfix that would otherwise receive HTTP 409 because
  the tag cannot yet be published, the bot returns HTTP 202.

### Alternatives considered

- **A1. Wait 4 hours before publishing a security hotfix.** The November attack began in less than 4 hours. R1
  excludes this delay.

## Consequences

Negative:

- Clients that retry after HTTP 409 receive HTTP 202 for the case in R3. Four teams have scripts that wait and retry
  on HTTP 409. This change lets publication proceed without the delay. The repository has no `POST /publish` test
  showing the changed response.

Follow-ups:

- Ask the release managers to add an exception to example/org-release-standards ADR-0005 R3 for ADR-0005 R1, effective
  while ADR-0005 R1 binds.
````

### Message to the user

The hotfix proposal conflicts with ADR-0004 R1. The accepted cooldown record stays unchanged. Because the normal cooldown must remain in a record of its own, I propose a separate replacement record for the normal cooldown. It would replace ADR-0004 R1 and retain the 48-hour policy for releases that are not security hotfixes. The two new records need to be accepted together; until the replacement binds, ADR-0004 R1 still governs.

The proposal also conflicts with example/org-release-standards ADR-0005 R3. The release managers need to add the exception described in the follow-up; the rules contradict each other until they do.

Would you like the separate cooldown replacement record drafted? What migration or coordination should the four teams use for their retry scripts?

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

## Decision

We will store the idempotency key of each order request with its answer, and answer a repeated request from there.

### Rules

#### Repeated requests

- **R1** (`orders`). An order request whose idempotency key is stored gets the stored answer, and enters no order.
- **R2** (`orders`). The service stores an order request's idempotency key for 24 hours from the end of processing
  that request.
````

### File: docs/adr/0010-use-event-sourcing-for-the-order-book.md

````markdown
---
status: Rejected
---

# Use event sourcing for the order book

## Context

The service keeps current orders in PostgreSQL tables. In a trial of event sourcing, rebuilding one projection from the
journal took 5 hours. The exchange closes for 40 minutes each night.

## Decision

We proposed writing every change of an order to an event journal and computing the current book from that journal.

### Rules

#### Order book

- **R1** (`orders`). The service writes every change of an order to an event journal.
- **R2** (`orders`). The service computes the current order book from the event journal.

### Justification

We declined the proposal because projection layout changes require a rebuild from the journal, and the trial rebuild
exceeded the nightly closure. We would reconsider event sourcing if rebuilds became much faster.

## Open points

- **O1.** Would the event journal be retained for 2 years or 10 years? @data-lead would decide; the answer would affect
  the proposed journal in R1.
````

### Message to the user

I clarified ADR-0009 R2 in place: the 24 hours start when request processing ends. A request that takes 3 hours to process therefore retains its key for 24 hours after those 3 hours.

I checked the existing record’s facts myself: its status, context, decision, ADR-0009 R1, and 24-hour duration remain; ADR-0009 R2 gains the start point. Would a reader who did not write the change check that comparison?

ADR-0010 records the declined proposal without forbidding event sourcing. The journal retention question remains unanswered for @data-lead.
