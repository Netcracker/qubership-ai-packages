## Request 1

### File: docs/adr/0005-publish-security-hotfixes-at-once.md

````markdown
# Publish a security hotfix at once

## Status

Proposed

### Related ADRs

- [ADR-0004: Let a tag rest for 48 hours before it is published](0004-release-cooldown.md)
- [ADR-0006: Let a tag rest for 48 hours before it is published, except for a security hotfix](0006-release-cooldown-except-hotfixes.md)
- [example/org-release-standards ADR-0005: Keep weekends free of releases](https://github.com/example/org-release-standards/blob/main/docs/adr/0005-quiet-weekends.md)

## Context

In November 2026, a fix for a leaked signing key was ready on a Friday evening and went out on Monday. The attack
started on Saturday. Two rules hold back such a fix: the cooldown of ADR-0004 R1 and the weekend ban of
example/org-release-standards ADR-0005 R3.

Before this record, `POST /publish` answers HTTP 409 while a tag may not be published yet. Four teams have scripts that
wait and ask again when they get HTTP 409.

## Decision

We will publish a security hotfix at once, without a cooldown and on any day of the week.

### Terms

- **security hotfix**: a release whose pull request has the label `security-hotfix`.

### Rules

#### Publishing

- **R1** (`publish`). When a client asks the bot to publish the tag of a security hotfix, the bot publishes the tag at
  once: neither the age of the tag nor the day of the week delays it.
- **R2** (`api`). `POST /publish` answers HTTP 202 to a request for the tag of a security hotfix where the age of the
  tag or the day of the week would hold back any other release.

#### Configuration

- **R3** (`policy`). `.release-bot.yaml` sets `hotfix_bypass` to `true`.

### Alternatives considered

- **A1. A shorter cooldown of 4 hours for security hotfixes.** Rejected by R1: the attack in November took less than
  4 hours.

## Consequences

Negative:

- A security hotfix goes out without the time to find a mistake that the cooldown of ADR-0006 R1 gives, and possibly on
  a weekend, when few people are on duty (R1). The team accepts this risk so that a fix can arrive before an attack.
- Existing clients get HTTP 202 for a security hotfix where they got HTTP 409 before (R2). This affects the scripts of
  the four teams that ask again on HTTP 409.

Follow-ups:

- In example/org-release-standards, replace example/org-release-standards ADR-0005 R3 with a rule that exempts the
  releases that example/release-bot ADR-0005 R1 covers. The release managors own that repository.
````

### File: docs/adr/0006-release-cooldown-except-hotfixes.md

````markdown
# Let a tag rest for 48 hours before it is published, except for a security hotfix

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
  earlier than that many hours after the tag was created, except for the tag of a security hotfix, which ADR-0005 R1
  decides. This exception holds only while ADR-0005 R1 binds the change.

### Justification

The length of the cooldown is the same as in ADR-0004. This record replaces ADR-0004 because ADR-0004 R1 has no
exception, and ADR-0005 R1 needs one.

## Consequences

Follow-ups:

- When this record is accepted, set the status of ADR-0004 to `Superseded`, and link this record under its **Related
  ADRs** with "replaced whole by it".
````

### Message to the user

I wrote the hotfix decision as two records, both `Proposed`:

- **ADR-0005** holds the hotfix decision: publishing at once (ADR-0005 R1), the HTTP 202 answer (ADR-0005 R2), and `hotfix_bypass: true` (ADR-0005 R3). The 4-hour cooldown is listed as a rejected alternative.
- **ADR-0006** holds the normal cooldown and nothing else. It stays at 48 hours, and ADR-0006 R1 now has an exception for security hotfixes.

ADR-0004 is accepted, so it cannot take an exception. ADR-0006 replaces it whole, and I left ADR-0004 unchanged for now.

**Accept ADR-0005 and ADR-0006 together.** Until ADR-0006 is accepted, ADR-0004 R1 still applies and contradicts ADR-0005 R1. On acceptance, add the date to both records, set ADR-0004 to `Superseded`, and link it to ADR-0006. People who look up the cooldown in ADR-0004 will then find the new record.

**The weekend ban needs a change by the release managers.** example/org-release-standards ADR-0005 R3 conflicts with example/release-bot ADR-0005 R1 until they replace it. That record is accepted too, so they need a new record with a rule such as:

> No automation publishes a release on a Saturday or a Sunday, except a release that example/release-bot ADR-0005 R1 covers. This exception holds only while example/release-bot ADR-0005 R1 binds the change.

**Not done here:** this change contains only the records. `.release-bot.yaml` and the bot's code still have to follow. Warn the four teams before the HTTP 202 answer ships, because their scripts may handle only HTTP 409 as "not published yet".

**The reading guide has gaps.** I suggest these additions to `docs/adr/README.md` in the same change:

- A `Proposed` rule that replaces or conflicts with an accepted rule does not bind until its record is accepted. As written, the guide makes ADR-0004 R1 and ADR-0005 R1 bind at the same time.
- Authors of code also read **Related ADRs**, and skip a rule that its own record names there as replaced.
- The `Implements` and `Defers` trailers get an example and their conditions.

Questions:

1. Has the team signed off on both records, and on which date? If so, they can become `Accepted`.
2. Who may set the label `security-hotfix`? Anyone who can set it can skip both waiting periods, and the notes set no limit.
3. Shall I make the additions to the reading guide?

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
- **R2** (`orders`). The service stores the idempotency key of an order request for 24 hours, counted from the end of
  the processing of that request, not from its arrival.

### Justification

A request with a large batch of orders can take 3 hours to process. If the 24 hours started at its arrival, the
processing time would shorten the time in which the client can safely repeat the request (R2).
````

### File: docs/adr/0010-event-sourcing-for-the-order-book.md

````markdown
---
status: Rejected
---

# Compute the order book from an event journal

## Context

The service keeps the current orders in PostgreSQL tables. The proposal was to use event sourcing instead.

With event sourcing, the tables that the screens read, the projections, have to be rebuilt from the journal whenever
their layout changes. In the trial, one rebuild took 5 hours. The exchange is closed for 40 minutes a night.

## Decision

The team declined this proposal on December 18, 2026: we will write every change of an order to an event journal, and
compute the current book from it.

### Terms

- **event journal**: the stored sequence of all changes of orders.

### Rules

#### Event journal

- **R1** (`orders`). The service writes every change of an order to the event journal.
- **R2** (`orders`). The service computes the current book from the event journal.
- **R3** (`orders`). The service keeps each entry of the event journal for `<journal retention>`.

### Justification

The team declined the proposal because a rebuild of the projections does not fit into the time in which the exchange is
closed. The team does not rule out event sourcing for good, and would look at it again with a much faster rebuild.

## Open points

- **O1.** How long does the event journal have to be kept: 2 years or 10 years? @data-lead decides. Affects R3. The
  question had no answer when the proposal was declined.
````

### Message to the user

Both results of the December 18 meeting are in the records:

- **ADR-0009 R2, edited in place.** The 24 hours now count from the end of the processing of the request, not from its arrival. I added the 3-hour batch as the reason. ADR-0009 is still `Proposed`, so it needs no new record.
- **ADR-0010, new, with the status `Rejected`.** It records the event sourcing proposal, why you declined it, and that a much faster rebuild would be a reason to look at it again. Its rules describe what was proposed and bind nothing. It does not forbid event sourcing.

The journal retention (2 or 10 years, for @data-lead to say) stays in ADR-0010 as an open point. It does not block merging a rejected record, and it needs an answer only if the proposal comes back.

`Rejected` is a new status in this repository, because none of the three records you showed me has a word for a declined proposal. ADR-0010 has no `date` field, since that field holds the date of acceptance. The date of the meeting is in the text.

Questions:

1. What should happen when a request is repeated while the first one is still being processed? No answer is stored yet, so ADR-0009 R1 does not settle this case, and with a large batch it can last 3 hours. I suggest that you decide this before ADR-0009 is approved.
2. What was event sourcing meant to improve? The notes do not say. One sentence about it in ADR-0010 would help whoever raises the idea next spring.
