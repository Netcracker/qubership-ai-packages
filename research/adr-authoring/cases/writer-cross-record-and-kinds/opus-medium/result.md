## Request 1

### File: docs/adr/0005-publish-security-hotfixes-at-once.md

````markdown
# Publish a security hotfix at once

## Status

Proposed

### Related ADRs

- [ADR-0004: Let a tag rest for 48 hours before it is published](0004-release-cooldown.md)
- [ADR-0006: Keep a 48-hour cooldown as the default before a tag is published](0006-default-release-cooldown.md)
- [example/org-release-standards ADR-0005: Keep weekends free of releases](https://github.com/example/org-release-standards/blob/HEAD/docs/adr/0005-quiet-weekends.md)

## Context

In November, a fix for a leaked signing key was ready on a Friday evening and was published on Monday. The attack
started on Saturday and took less than 4 hours.

Two rules hold up such a fix: the cooldown of ADR-0004 R1, which ADR-0006 R1 takes over, and the weekend ban of
example/org-release-standards ADR-0005 R3.

Four teams have scripts that call `POST /publish`, and that wait and ask again when they get HTTP 409. The bot gives
that answer while a tag may not be published yet.

## Decision

We will publish a security hotfix at once, without a cooldown and on any day of the week.

### Terms

- **security hotfix**: a release whose pull request has the label `security-hotfix`.

### Rules

#### Publishing

- **R1** (`publish`). When a client asks the bot to publish the tag of a security hotfix, the bot publishes the tag at
  once, whatever the age of the tag and whatever the day of the week, Saturday and Sunday included.
- **R2** (`policy`). `.release-bot.yaml` sets `hotfix_bypass` to `true`.

#### Answer to the client

- **R3** (`api`). When a client asks for the tag of a security hotfix at a time when a cooldown or a weekend ban would
  hold up a release without the label `security-hotfix`, `POST /publish` answers with HTTP 202.

### Justification

R1 lifts both holds because either one alone would have kept the November fix back until after the attack started. The
conflict with example/org-release-standards ADR-0005 R3 is deliberate.

### Alternatives considered

- **A1. Give security hotfixes a shorter cooldown of 4 hours.** Rejected by R1: the November attack took less than 4
  hours, so a fix held for that long can arrive after the damage is done.

## Consequences

Negative:

- A mistake in a security hotfix reaches users without the time that a cooldown gives the owning team to find it, and on
  a weekend few people are on duty to repair it (R1). In return, the fix can reach users before an attack does.
- Anyone who can set the label `security-hotfix` on a pull request can have its release published at once (R1).
- Clients get HTTP 202 for a security hotfix where they got HTTP 409 before (R3). Scripts that only expect HTTP 409 while
  a tag is held up may not handle the new answer.

Follow-ups:

- In example/org-release-standards, which the release managers own, replace
  example/org-release-standards ADR-0005 R3 with a rule that exempts the releases that R1 covers.
- Ask the four teams whose scripts wait on HTTP 409 to check that the scripts handle HTTP 202 (R3).
````

### File: docs/adr/0006-default-release-cooldown.md

````markdown
# Keep a 48-hour cooldown as the default before a tag is published

## Status

Proposed

### Related ADRs

- [ADR-0004: Let a tag rest for 48 hours before it is published](0004-release-cooldown.md): replaces it whole
- [ADR-0005: Publish a security hotfix at once](0005-publish-security-hotfixes-at-once.md)

## Context

Twice in March, a library was published within an hour of its tag and withdrawn the same day, because the team that owns
it found a mistake. Users had already upgraded.

## Decision

By default, we will publish a tag only after a cooldown of 48 hours.

### Terms

- **security hotfix**: as ADR-0005 defines it.

### Rules

#### Cooldown

- **R1** (`policy`, `publish`). `release-policy.yaml` sets `cooldown_hours` to 48, and the bot publishes a tag no
  earlier than that many hours after the tag was created, except for the tag of a security hotfix, which
  ADR-0005 R1 covers. This exception, not the rest of this rule, holds only while ADR-0005 R1 binds the change.

### Justification

This record replaces ADR-0004 because ADR-0004 R1 has no exception for security hotfixes, and an accepted record cannot
gain one. The length of the cooldown stays as it was.

## Consequences

Follow-ups:

- When this record is accepted, set the status of ADR-0004 to `Superseded`, and add a link to this record with the words
  "replaced whole by it" under its **Related ADRs**.
````

### Message to the user

I wrote the decision down as two records, both `Proposed`:

- **ADR-0005** holds the hotfix decision: publishing at once (ADR-0005 R1), `hotfix_bypass: true` (ADR-0005 R2), and HTTP 202 (ADR-0005 R3). The 4-hour cooldown is recorded as a rejected alternative.
- **ADR-0006** holds the normal cooldown and nothing else. It is still 48 hours, now with an exception for ADR-0005 R1. It replaces ADR-0004, which is accepted and merged and so cannot take the exception itself.

**Accept both records together.** Until ADR-0006 is accepted, ADR-0004 R1 still applies to hotfixes. On acceptance, add the date to both records, set ADR-0004 to `Superseded`, and link it to ADR-0006. From then on, people who look up the cooldown in ADR-0004 are sent to ADR-0006. Any code comment or document that cites ADR-0004 R1 needs to cite ADR-0006 R1 instead.

**The weekend ban still conflicts.** I can't change example/org-release-standards from this branch. Its release managers need to replace example/org-release-standards ADR-0005 R3 with a rule that exempts the releases covered by example/release-bot ADR-0005 R1. Until they do, the two rules contradict each other for a hotfix on a Saturday or Sunday.

**Work that remains:**
- I changed no code or configuration. `.release-bot.yaml` still needs `hotfix_bypass: true`, along with the code that uses it.
- `POST /publish` has no test, so neither record names a check yet. Add the tests under **Confirmation** when they land.
- The four teams should check their scripts against HTTP 202 before this goes live.

**Questions:**
1. Has the team signed off on both records? If so, on what date? I can then mark them `Accepted`, as neither has an open point.
2. Who may set the `security-hotfix` label? As written, anyone who can label a pull request can skip both holds. If you want to limit that, it needs another rule in ADR-0005.
3. May I update `docs/adr/README.md` in the same change? It makes `Proposed` records bind, but does not say that a proposed rule which replaces or conflicts with an accepted one must wait for acceptance. That matters for these two records. I would also add:
   - **Related ADRs** to the list of what to read, and a note that a replaced rule no longer applies
   - an example of each trailer, `Implements` and `Defers`, and the conditions for using them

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
- **R2** (`orders`). The service stores the idempotency key of an order request until 24 hours after the end of the
  processing of that request.

### Justification

Counted from the arrival of the request, the 24 hours would include the processing time. A client whose batch took 3
hours to process would then have only 21 hours left to repeat the request safely (R2).
````

### File: docs/adr/0010-event-sourcing-for-the-order-book.md

````markdown
---
status: Rejected
---

# Use event sourcing for the order book

## Context

The service keeps the current orders in PostgreSQL tables. The design meeting on 2026-12-18 discussed event sourcing as
another way to keep them, and declined it.

With event sourcing, the tables that the screens read, the projections, have to be rebuilt from the event journal
whenever their layout changes. In the trial, one rebuild took 5 hours. The exchange is closed for 40 minutes a night.

## Decision

The proposal was: "We will write every change of an order to an event journal, and compute the current book from it."
The team declined it, so the rules of this record bind nothing. They describe what was proposed.

### Rules

#### Event journal

- **R1** (`orders`). The service writes every change of an order to the event journal.
- **R2** (`orders`). The service computes the current book from the event journal.

### Justification

The team declined the proposal because a rebuild of the projections does not fit into the time that the exchange is
closed at night (R2).

The team does not rule out event sourcing for good. It would look at the proposal again if a rebuild became much faster.

## Open points

- **O1.** How long does the event journal have to be kept: 2 years or 10 years? @data-lead decides. The answer affects
  R1.
````

### Message to the user

Both points from the December 18 meeting are in the records on this branch.

**ADR-0009, edited in place.** ADR-0009 R2 now says that a key is stored until 24 hours after the end of the processing of its request. I added the 3-hour batch as the reason. The record is still `Proposed`, so it needed no new record, and the rule keeps its number.

**ADR-0010, new, with the status `Rejected`.** It records the event sourcing proposal, why you declined it, and that you would look at it again if a rebuild became much faster. A rejected record binds nothing, so it does not forbid event sourcing. ADR-0010 R1 and ADR-0010 R2 only describe what was proposed. The retention question for @data-lead stays open as ADR-0010 O1, which does not stop a rejected record from merging.

The notes gave no year for the meeting, so I wrote 2026-12-18. Please correct it if that is wrong.

**Questions:**
1. What should happen when a client repeats a request while the first one is still being processed? With batches that take up to 3 hours, this can happen, and there is no stored answer to return yet. ADR-0009 R1 does not settle it, and the order could be entered twice. It needs an answer before ADR-0009 is approved.
2. Did the meeting name a rebuild time that would be fast enough to reopen event sourcing, such as one that fits into the 40 minutes? If so, I'll add it to ADR-0010.
