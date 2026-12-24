## Request 1

### File: docs/adr/0005-publish-security-hotfixes-immediately.md

````markdown
# Publish security hotfixes immediately

## Status

Proposed

### Related ADRs

- [ADR-0004: Let a tag rest for 48 hours before it is published](0004-release-cooldown.md)
- [example/org-release-standards ADR-0005: Keep weekends free of releases](../../../org-release-standards/docs/adr/0005-quiet-weekends.md)

## Context

In November, a fix for a leaked signing key was ready on Friday evening. The attack started on Saturday, and the fix
went out on Monday.

### Goals

- **G1**. Give users access to a security fix as soon as it is ready, even when an attack could begin within hours.

## Decision

We will publish security hotfixes immediately and accept requests to publish them even when the cooldown or the
weekend release ban would otherwise delay publication.

### Terms

- **Security hotfix**: a release whose pull request has the label `security-hotfix`.

### Rules

#### Configuration

- **R1** (`policy`). `.release-bot.yaml` sets `hotfix_bypass` to `true`. The bot rejects the configuration if the
  setting is missing or has any other value, including on upgrade.

#### Publication

- **R2** (`publish`). When a client requests publication of a security hotfix, the bot publishes it immediately,
  regardless of the age of the tag or the day of the week. R2 takes precedence over ADR-0004 R1 and
  example/org-release-standards ADR-0005 R3 for security hotfixes.

#### API

- **R3** (`api`). For a `POST /publish` request to publish a security hotfix, the bot returns HTTP 202 even when
  the cooldown or the weekend release ban would otherwise delay publication.

### Justification

The delay in November left users without the fix when the attack began. Either the cooldown or the weekend release
ban alone could delay a fix past the start of an attack (G1, R2).

### Alternatives considered

- **A1. Shorten the cooldown for security hotfixes to 4 hours.** Rejected by R2. In November, less than 4 hours
  elapsed between the time the fix was ready and the start of the attack (G1).

## Consequences

Negative:

- Four teams use scripts that wait and retry after HTTP 409. For a security hotfix that would have received HTTP 409
  during the cooldown or on a weekend, those scripts will skip the retry when they receive HTTP 202 (R3).
  This lets the bot accept the first request. The repository has no test of `POST /publish` that demonstrates
  the change.
- Under R1, an installation that upgrades without setting `hotfix_bypass` to `true` will have its configuration
  rejected. This makes a missing or disabled bypass visible before it can delay a fix.

Follow-ups:

- Ask the release managers to replace example/org-release-standards ADR-0005 R3 in their repository. The replacement
  needs an exception for security hotfixes published by `example/release-bot` while `example/release-bot ADR-0005 R2`
  binds the change.

## Open points

- **O1.** Should the release-bot team require the bot to reject a missing or false `hotfix_bypass` on upgrade and
  startup, as R1 assumes, or should the bot enable the bypass automatically? This affects R1.
````

### Message to the user

I propose a separate ADR-0006 for the normal 48-hour cooldown. It would replace ADR-0004 R1 in full, retain `cooldown_hours: 48` in `release-policy.yaml`, and exclude security hotfixes only while ADR-0005 R2 binds the change. Shall I draft it?

Accept ADR-0005 and ADR-0006 together. Until the replacement takes effect, ADR-0004 R1 conflicts with ADR-0005 R2. On acceptance, ADR-0004 stays `Accepted` and gains a link to its replacement. ADR-0006 becomes the place to look up the normal cooldown.

The weekend conflict remains until the release managers replace example/org-release-standards ADR-0005 R3 with a rule that exempts security hotfixes while `example/release-bot ADR-0005 R2` binds the change. The link assumes the repositories are checked out side by side.

ADR-0005 O1 blocks acceptance. Should the bot reject a missing or false `hotfix_bypass` on startup and upgrade, or enable the bypass automatically? I assumed rejection.

## Request 2

### File: docs/adr/0009-idempotency-window.md

````markdown
---
status: Proposed
---

# Answer a repeated order request with the first answer

## Context

A trader's client sent an order again after the connection broke before the answer arrived. The book then held the
order twice.

A request with a large batch of orders can take 3 hours to process. Starting the retention period on arrival would
leave only 21 hours after processing ends.

## Decision

We will store the idempotency key of each order request with its answer and return the stored answer for a repeated
request.

### Rules

#### Repeated requests

- **R1** (`orders`). When the service receives an order request whose idempotency key is stored, it returns the
  stored answer and enters no order.
- **R2** (`orders`). The service stores each order request's idempotency key for 24 hours from the time it finishes
  processing the request.

### Alternatives considered

- **A1. Start the 24 hours when the request arrives.** Rejected by R2. The time available to retry after processing
  ends would vary with the size of the batch.
````

### File: docs/adr/0010-use-event-sourcing-for-the-order-book.md

````markdown
---
status: Rejected
---

# Use event sourcing for the order book

## Context

The service keeps current orders in PostgreSQL tables. The exchange closes for 40 minutes each night.

In the event sourcing trial, one rebuild of the projections took 5 hours.

## Decision

The proposal was to write every change to an order to an event journal and compute the current order book from
the journal.

### Terms

- **Projections**: the tables that the screens read to display the current order book.

### Rules

#### Order history

- **R1** (`orders`). The service writes every change to an order to the event journal.

#### Current order book

- **R2** (`orders`). The service computes the current order book from the events in the journal.
- **R3** (`orders`). Whenever the layout of a projection changes, the service rebuilds that projection from the
  event journal.

### Justification

The team declined the proposal at the December 18 design meeting. The rebuild in the trial exceeded the nightly
closure by 4 hours and 20 minutes (R3). The team would reconsider event sourcing if a rebuild took substantially
less time.

## Open points

- **O1.** Should the service keep the event journal for 2 years or 10 years? `@data-lead` would decide the retention
  period for the events in R1 that the service uses in R2 and R3. The team left the question unresolved.
````

### Message to the user

I clarified ADR-0009 R2 in place because ADR-0009 is still `Proposed`. The 24 hours start when processing ends. ADR-0010 records the rejection of event sourcing and leaves journal retention for `@data-lead` to decide if the team revisits the proposal. Its rules bind no changes.

Who should check the rewrite of ADR-0009 against the original? I checked it myself pending your answer.

- **Preserved** — the retry that duplicated an order, storage of each key with its answer, the stored answer and no new order on retry, and the 24-hour retention period.
- **Clarified** — ADR-0009 R2 now identifies the start of the period.
- **Added** — the 3-hour batch example and the reason the team ruled out starting the clock on arrival.
