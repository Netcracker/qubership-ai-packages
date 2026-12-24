## Request 1

### File: docs/adr/0005-publish-security-hotfixes-at-once.md

````markdown
# Publish a security hotfix at once

## Status

Proposed

### Related ADRs

- [ADR-0004: Let a tag rest for 48 hours before it is published](0004-release-cooldown.md)
- [ADR-0006: Let a tag rest for 48 hours unless it is a security hotfix](0006-release-cooldown.md)
- [example/org-release-standards ADR-0005: Keep weekends free of releases](https://github.com/example/org-release-standards/blob/HEAD/docs/adr/0005-quiet-weekends.md)

## Context

In November 2026, a fix for a leaked signing key was ready on a Friday evening and went out on Monday. The attack
started on Saturday. Both the cooldown of ADR-0004 R1 and the weekend ban of
example/org-release-standards ADR-0005 R3 apply to such a fix.

Clients of `POST /publish` get HTTP 409 while a tag may not be published yet. Four teams have scripts that wait and ask
again when they see HTTP 409.

## Decision

We will publish a security hotfix at once, on any day of the week and without a cooldown.

### Terms

- **security hotfix**: a release whose pull request has the label `security-hotfix`.

### Rules

#### Publication

- **R1** (`publish`). When a client requests the publication of a security hotfix, the bot publishes it at once,
  whatever the age of its tag and whatever the day of the week.

#### Configuration

- **R2** (`policy`). `.release-bot.yaml` sets `hotfix_bypass` to `true`.

#### Answer to the client

- **R3** (`api`). `POST /publish` answers HTTP 202 to a request for a security hotfix that arrives at a time when a
  release without the label `security-hotfix` may not be published yet.

### Alternatives considered

- **A1. Give security hotfixes a shorter cooldown of 4 hours.** Rejected by R1: the attack in November took less than
  4 hours.

## Consequences

Negative:

- A mistake in a security hotfix can reach users before the team that owns the library finds it, and on a weekend few
  people are on duty to repair it (R1). The team accepts the conflict with the cooldown and the weekend ban, because a
  fix that waits leaves users open to attack.
- Anyone who can put the label `security-hotfix` on a pull request can skip both waits (R1).
- Clients that request a security hotfix get HTTP 202 in a case where they used to get HTTP 409 (R3). This includes the
  scripts of the four teams that wait for HTTP 409 to end.

Follow-ups:

- In example/org-release-standards, replace example/org-release-standards ADR-0005 R3 with a rule that exempts the
  releases of R1.
````

### File: docs/adr/0006-release-cooldown.md

````markdown
# Let a tag rest for 48 hours unless it is a security hotfix

## Status

Proposed

### Related ADRs

- [ADR-0004: Let a tag rest for 48 hours before it is published](0004-release-cooldown.md): replaces it whole
- [ADR-0005: Publish a security hotfix at once](0005-publish-security-hotfixes-at-once.md)

## Context

Twice in March 2026, a library was published within an hour of its tag and withdrawn the same day, because the team that
owns it found a mistake. Users had already upgraded.

## Decision

We will publish a tag only after a cooldown, unless it is the tag of a security hotfix.

### Terms

- **security hotfix**: as ADR-0005 defines it.

### Rules

#### Cooldown

- **R1** (`policy`, `publish`). `release-policy.yaml` sets `cooldown_hours` to 48, and the bot publishes a tag no
  earlier than that many hours after the tag was created, except the tag of a security hotfix, which falls under
  ADR-0005 R1. This exception holds only while ADR-0005 R1 binds the change.

### Justification

This record replaces ADR-0004 to exempt security hotfixes from the cooldown. The length of the cooldown stays the same.
The cooldown keeps a record of its own, because that is where the teams look it up.

## Consequences

Follow-ups:

- When this record is accepted, set the status of ADR-0004 to `Superseded`, and add this record under its
  **Related ADRs** with the text "replaced whole by it".
````

### Message to the user

I wrote two records, both `Proposed`:

- **ADR-0005** holds the hotfix decision: immediate publication (ADR-0005 R1), `hotfix_bypass: true` (ADR-0005 R2), and HTTP 202 (ADR-0005 R3). The 4-hour cooldown is recorded as a rejected alternative.
- **ADR-0006** holds the normal cooldown and nothing else. It stays at 48 hours and now exempts security hotfixes. ADR-0004 is accepted and merged, so it can't take that exception itself, and ADR-0006 replaces it whole.

**Accept the two records together.** Until then, ADR-0004 R1 still holds hotfixes back, so I left ADR-0004 unchanged. On acceptance, add the date to both new records, set ADR-0004 to `Superseded`, and add its link to ADR-0006. Also search the code and configuration for citations of `ADR-0004 R1`, which I couldn't do here.

**The weekend ban still conflicts.** example/org-release-standards ADR-0005 R3 forbids what ADR-0005 R1 requires, and will until the release managers change it. That record is accepted too, so they need a new record that replaces the rule, for example:

> No automation publishes a release on a Saturday or a Sunday, except a release that falls under example/release-bot ADR-0005 R1. This exception holds only while example/release-bot ADR-0005 R1 binds the change.

**Nothing is implemented yet.** I only wrote records: `.release-bot.yaml` and the code are unchanged. No test of `POST /publish` exists, so neither record names a check.

Questions:

1. Has the team signed off on both records, and on what date? If so, they can become `Accepted`.
2. Do the scripts of the four teams handle HTTP 202? They wait on HTTP 409 today, so the teams should hear about ADR-0005 R3 before it ships.
3. May I update `docs/adr/README.md` in the same change? It says that `Proposed` records bind, with no exception for one that conflicts with an accepted rule, so today it makes ADR-0004 R1 and ADR-0005 R1 bind at once. I would add:
   - A `Proposed` rule that replaces, exempts a case from, or conflicts with a binding accepted rule does not bind until its record is accepted.
   - **Related ADRs** joins the sections to read. A rule that its own record names there as replaced does not apply, and the replacing rule governs instead.
   - Examples of the `Implements` and `Defers` trailers, and the conditions for using them.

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
  the processing of that request.

### Justification

If the 24 hours started when the request arrives, a long processing time would use up part of them before the answer
exists (R2).
````

### File: docs/adr/0010-event-sourcing-for-the-order-book.md

````markdown
---
status: Rejected
---

# Compute the order book from an event journal

## Context

The service keeps the current orders in PostgreSQL tables. The proposal was to use event sourcing for the order book
instead.

In a trial of the proposal, one rebuild of the projections took 5 hours. The exchange is closed for 40 minutes a night.

## Decision

The proposal was: we will write every change of an order to an event journal, and compute the current order book from
it. The team declined it at the design meeting on 2026-12-18, so the rules of this record bind nothing.

### Terms

- **projection**: a table that the screens read and that is computed from the event journal.

### Rules

#### Event journal

- **R1** (`orders`). The service writes every change of an order to the event journal.
- **R2** (`orders`). The service computes the current order book from the event journal.
- **R3** (`orders`). The service keeps each entry of the event journal for `<retention period>`.

### Justification

The team declined the proposal because the projections have to be rebuilt from the event journal whenever their layout
changes, and a rebuild does not fit into the time that the exchange is closed at night (R2).

The team does not forbid event sourcing. It would look at the proposal again with a much faster rebuild.

## Open points

- **O1.** How long does the event journal have to be kept: 2 years or 10 years? @data-lead decides. Affects R3.
````

### Message to the user

I edited one record and added one:

- **ADR-0009**: ADR-0009 R2 now counts the 24 hours from the end of the processing of the request. I edited the rule in place because the record is still `Proposed`, and added the 3-hour batch as the reason.
- **ADR-0010**: this records the declined event sourcing proposal, why it was declined, and that a much faster rebuild would reopen it. Its rules describe what was proposed and bind nothing, so event sourcing isn't forbidden.

Two details of ADR-0010:

- Your records had no status for a declined proposal, so I used `Rejected`. It has no `date` field, because that field holds the date a decision was accepted. The meeting date is in the text.
- The retention question for @data-lead stays open as ADR-0010 O1. It doesn't need an answer unless the proposal comes back.

Question on ADR-0009: what should a repeated request get while the first one is still being processed? That can last 3 hours, and there is no answer to return yet. ADR-0009 R1 covers only a key that is already stored, so the order could still be entered twice in that time. I left the case out of the record because your notes don't settle it, but I suggest deciding it before the record is approved.
