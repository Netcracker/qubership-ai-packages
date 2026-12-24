## Request 1

### File: docs/adr/0005-publish-security-hotfixes-at-once.md

````markdown
# Publish security hotfixes at once

## Status

Proposed

### Related ADRs

- [ADR-0004: Let a tag rest for 48 hours before it is published](0004-release-cooldown.md): ADR-0005 R1 replaces ADR-0004 R1. A separate replacement is needed for releases that are not security hotfixes.
- [example/org-release-standards ADR-0005: Keep weekends free of releases](https://github.com/example/org-release-standards/blob/main/docs/adr/0005-quiet-weekends.md)

## Context

In November, a fix for a leaked signing key was ready on a Friday evening and was released on Monday. The attack started
on Saturday.

## Decision

We will publish security hotfixes without waiting for the cooldown or the weekend release restriction.

### Terms

- **Security hotfix**: a release whose pull request has the `security-hotfix` label.

### Rules

#### Publication

- **R1** (`publish`). The bot publishes a security hotfix at once, without waiting for the cooldown or for a weekday.
- **R2** (`policy`). `.release-bot.yaml` sets `hotfix_bypass` to `true`.

#### API

- **R3** (`api`). For a `POST /publish` request for a security hotfix, the bot returns HTTP 202 where it would otherwise
  return HTTP 409 because the tag cannot yet be published.

### Alternatives considered

- **A1. Apply a four-hour cooldown to security hotfixes.** The November attack took less than four hours.

## Consequences

Negative:

- For the case in R3, four teams have scripts that wait and retry on HTTP 409. Those scripts will receive HTTP 202
  instead.

Follow-ups:

- Ask the release managers to replace example/org-release-standards ADR-0005 R3 with a rule that exempts security
  hotfixes from the weekend restriction.
- When this record and the separate cooldown replacement are accepted, add the replacement relationship to ADR-0004.
````

### Message to the user

ADR-0005 is proposed. Its publication rule replaces ADR-0004 R1, so the remaining cooldown cases need a separate record to preserve the normal 48-hour cooldown. Would you like a second proposed record for that replacement? The two records need to be accepted together. Until then, ADR-0004 R1 continues to govern in full.

The proposed hotfix behavior also conflicts with example/org-release-standards ADR-0005 R3 until the release managers replace that accepted rule with one that exempts security hotfixes.

The existing ADR guide needs an update: it should explain which proposed rules bind, include Related ADRs in the reading list, and spell out the trailer conditions and examples. Would you like that update in the same change?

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
- **R2** (`orders`). The service stores each idempotency key for 24 hours from the end of processing its request.
````

### File: docs/adr/0010-use-event-sourcing-for-the-order-book.md

````markdown
---
status: Rejected
---

# Use event sourcing for the order book

## Context

The service keeps current orders in PostgreSQL tables. In a trial, rebuilding a projection from an event journal took
five hours. The exchange closes for 40 minutes each night.

## Decision

We proposed writing each change of an order to an event journal and computing the current book from the journal.

### Rules

#### Order book

- **R1** (`orders`). The service writes each change of an order to an event journal.
- **R2** (`orders`). The service computes the current order book from the event journal.
- **R3** (`orders`). The service retains the event journal for `<retention period>`.

### Justification

The team declined the proposal because projection rebuilds are needed when their layout changes, and the trial rebuild
took longer than the nightly closure. A much faster rebuild would prompt another review.

## Open points

- **O1.** Should the event journal be retained for two years or ten years? @data-lead decides. This affects R3.
````

### Message to the user

I clarified ADR-0009 R2 in place: the 24-hour retention period starts when request processing ends. A three-hour request therefore retains its key for 27 hours from arrival.

ADR-0010 records the declined event-sourcing proposal. It imposes no binding rules and leaves the retention question open for @data-lead if the proposal is revisited.
