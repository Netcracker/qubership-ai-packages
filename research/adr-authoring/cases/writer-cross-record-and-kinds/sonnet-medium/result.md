## Request 1

### File: docs/adr/0005-publish-security-hotfixes-at-once.md

````markdown
# Publish security hotfixes at once

## Status

Proposed

### Related ADRs

- [ADR-0006: Let a tag rest for 48 hours before it is published](0006-release-cooldown.md)
- [example/org-release-standards ADR-0005: Keep weekends free of releases](https://github.com/example/org-release-standards/blob/main/docs/adr/0005-quiet-weekends.md)

## Context

In November, a fix for a leaked signing key was ready on a Friday evening and went out on Monday. The attack started on
Saturday and took less than 4 hours.

Clients ask the bot to publish a tag with `POST /publish`, and get HTTP 409 while the tag may not be published yet. Four
teams have scripts that wait and ask again when they get 409.

### Goals

- **G1**. Get a security fix to users before an attacker can use the flaw.

## Decision

We will publish a security hotfix at once, without the release cooldown and also on a weekend.

### Rules

#### Security hotfixes

- **R1** (`policy`, `publish`). `.release-bot.yaml` sets `hotfix_bypass: true`. Where the key has another value or is
  absent, the bot treats a release whose pull request has the label `security-hotfix` like any other release.
- **R2** (`publish`). Except as R1 states, the bot publishes a release whose pull request has the label
  `security-hotfix` as soon as `POST /publish` asks for it. The release waits neither for the cooldown of
  ADR-0006 R1 nor for the end of a weekend that
  example/org-release-standards ADR-0005 R3 closes to publishing.
- **R3** (`api`). Where that cooldown or that weekend ban would hold back a release that R2 publishes,
  `POST /publish` answers HTTP 202 instead of HTTP 409.

### Justification

Both the cooldown and the weekend ban delay a fix, and in November the delay left users exposed when the attack started
(G1, R2).

### Alternatives considered

- **A1. Give security hotfixes a shorter cooldown of 4 hours.** The November attack took less than 4 hours (G1).
  Rejected by R2.
- **A2. Let a security hotfix wait like any other release.** This is the earlier answer that this record reverses. The
  November fix waited until Monday (G1). Rejected by R2.

## Consequences

Negative:

- A mistake in a security hotfix reaches users with no cooldown in which the owning team can find it (R2).
- Anyone who can put the `security-hotfix` label on a release's pull request can skip the cooldown and the weekend ban
  (R2).
- The scripts of four teams get HTTP 202 for a security hotfix where they got HTTP 409 (R3). A script that does not
  handle 202 needs a change.
- R2 conflicts with
  example/org-release-standards ADR-0005 R3 on a weekend until that repository exempts security hotfixes.

Follow-ups:

- Ask the release managers for a record in example/org-release-standards that replaces
  example/org-release-standards ADR-0005 R3 with a rule that exempts the releases of R2.
- Tell the four teams that `POST /publish` answers HTTP 202 for a security hotfix (R3).
````

### File: docs/adr/0006-release-cooldown.md

````markdown
# Let a tag rest for 48 hours before it is published

## Status

Proposed

### Related ADRs

- [ADR-0004: Let a tag rest for 48 hours before it is published](0004-release-cooldown.md): replaces it whole
- [ADR-0005: Publish security hotfixes at once](0005-publish-security-hotfixes-at-once.md)

## Context

Twice in March, a library was published within an hour of its tag and withdrawn the same day, because the team that owns
it found a mistake. Users had already upgraded.

## Decision

We will publish a tag only after a cooldown.

### Rules

#### Cooldown

- **R1** (`policy`, `publish`). `release-policy.yaml` sets `cooldown_hours` to 48, and the bot publishes a tag no
  earlier than that many hours after the tag was created, except for a release that
  ADR-0005 R2 publishes. This exception holds only while
  ADR-0005 R2 binds the change.

### Justification

The cooldown stays at 48 hours. This record replaces ADR-0004 because security hotfixes are now exempt, and an accepted
record cannot take a new exception.
````

### Message to the user

I wrote two records:

- **ADR-0005** covers the security hotfixes.
- **ADR-0006** takes over the normal 48-hour cooldown, is about nothing else, and replaces ADR-0004 whole. ADR-0004 is accepted, so the hotfix exception can't be added to it.

**Sign-off.** Both are `Proposed` because I don't have an acceptance date. Has the team signed off, and on what date? The two should be accepted together. At that point:

- Both get `Accepted` and a `### Date`.
- ADR-0004 gets the status `Superseded`.
- ADR-0004 gets this line under `### Related ADRs`, so people who look there find the new record: `- [ADR-0006: Let a tag rest for 48 hours before it is published](0006-release-cooldown.md): replaced whole by it`

**The weekend ban is still in conflict.** The release managers own example/org-release-standards, and this branch can't change it. They need a new record that replaces example/org-release-standards ADR-0005 R3 with a rule that exempts the releases of ADR-0005 R2 in this repository. Until then, a weekend hotfix meets our rule and breaks theirs.

**Your reading guide needs a fix.** It says `Proposed` records bind, so someone writing code now would see ADR-0004 R1 and the new rules contradicting each other. I suggest adding this to `docs/adr/README.md`, in the same change:

> A `Proposed` rule that replaces an accepted rule, exempts a case from it, or conflicts with it does not bind until it is accepted. A rule that its own record names as replaced under **Related ADRs** does not apply; the replacing rule governs.

The guide should also list **Related ADRs** among the sections to read, and spell out the conditions for the two trailers.

**Please check these points:**

- I read `hotfix_bypass` as an on/off switch: without `true`, the label does nothing (ADR-0005 R1).
- Anyone who can label a release's pull request can skip both waits. If only some people should be able to, that needs a rule.
- The record mentions the leaked signing key incident. Check that this is fine wherever these records can be read.
- I checked myself that ADR-0006 keeps everything ADR-0004 decided.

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
- **R2** (`orders`). The service stores the idempotency key of an order request for 24 hours, counted from the end of
  the processing of that request, not from its arrival.

### Alternatives considered

- **A1. Count the 24 hours from the arrival of the request.** Processing can use up to 3 of those hours for a large
  batch. Rejected by R2.
````

### File: docs/adr/0010-event-sourcing-for-the-order-book.md

````markdown
---
status: Rejected
---

# Keep every change of an order in an event journal and compute the book from it

## Context

The service keeps the current orders in PostgreSQL tables. The proposal was event sourcing: write every change of an
order to an event journal, and compute the current book from the journal. The design meeting on 2026-12-18 discussed the
proposal and declined it.

The tables that the screens read, called projections, have to be rebuilt from the journal whenever their layout changes.
In a trial, one rebuild took 5 hours. The exchange is closed for 40 minutes a night.

## Decision

We will write every change of an order to an event journal and compute the current book from it.

### Rules

#### Event journal

- **R1** (`orders`). The service writes every change of an order to an event journal.
- **R2** (`orders`). The service computes the current book from the event journal.

### Justification

The proposal was declined because a rebuild of the projections takes far longer than the nightly closure.

The team does not want to rule out event sourcing for good. A much faster rebuild is the reason to look at it again.

## Open points

- **O1.** How long would the journal have to be kept: 2 years or 10? @data-lead decides. Affects R1.
````

### Message to the user

I updated ADR-0009 R2 so the 24 hours count from the end of processing, and added ADR-0010 for event sourcing.

- **ADR-0010 is `Rejected`**, so it forbids nothing. It records why you declined the proposal and what would reopen it. It has no date field; the meeting date is in the Context.
- **Retention is still unanswered.** It stays in ADR-0010 as an open point for @data-lead.
- **ADR-0009 stays `Proposed`.**

**A gap in ADR-0009 that you should settle before accepting it:** what happens if a client repeats a request while the first one is still being processed? With large batches, that window can be 3 hours. ADR-0009 R1 covers only a stored key, and the Decision stores the key with its answer. If there is no answer yet, the repeat could enter the orders a second time, which is the problem this record is meant to fix.

Should the repeat be rejected as "still in progress", or should it wait for the first answer? I haven't added a rule for this.
