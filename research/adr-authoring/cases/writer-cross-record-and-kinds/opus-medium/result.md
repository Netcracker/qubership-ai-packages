## Request 1

### File: docs/adr/0005-publish-security-hotfixes-at-once.md

````markdown
# Publish security hotfixes at once

## Status

Proposed

### Related ADRs

- [ADR-0004: Let a tag rest for 48 hours before it is published](0004-release-cooldown.md)
- [ADR-0006: Let a tag rest for 48 hours before a normal release](0006-normal-release-cooldown.md)
- [example/org-release-standards ADR-0005: Keep weekends free of releases](https://github.com/example/org-release-standards/blob/HEAD/docs/adr/0005-quiet-weekends.md)

## Context

In November 2026, a fix for a leaked signing key was ready on a Friday evening and was published on Monday. The attack
started on Saturday.

## Decision

We will publish a security hotfix as soon as a client asks for it, on any day of the week.

### Terms

- **security hotfix**: a release whose pull request has the label `security-hotfix`.

### Rules

#### Publishing

- **R1** (`publish`). When a client asks the bot to publish the tag of a security hotfix, the bot publishes the tag at
  once, whatever the age of the tag and the day of the week.

#### Configuration

- **R2** (`policy`). `.release-bot.yaml` sets `hotfix_bypass` to `true`.

#### Answer to the client

- **R3** (`api`). `POST /publish` answers HTTP 202 to a request for a security hotfix whose tag is younger than the
  `cooldown_hours` of `release-policy.yaml`, and to a request for a security hotfix on a Saturday or a Sunday.

### Alternatives considered

- **A1. Give security hotfixes a shorter cooldown of 4 hours.** Rejected by R1: the attack in November took less than
  4 hours.

## Consequences

Negative:

- A mistake in a security hotfix can reach users before the team that owns the library finds it, because the hotfix
  skips the cooldown of ADR-0006 R1. On a weekend, few people are on duty to repair it. We accept both risks to get the
  fix to users before an attack starts (R1).
- Clients get HTTP 202 for a security hotfix where they got HTTP 409 before (R3). Four teams have scripts that wait and
  ask again when they get HTTP 409.

Follow-ups:

- In example/org-release-standards, replace
  example/org-release-standards ADR-0005 R3 with a rule that excepts the releases that
  example/release-bot ADR-0005 R1 covers.
- Check that the scripts of the four teams treat HTTP 202 from `POST /publish` as success.
````

### File: docs/adr/0006-normal-release-cooldown.md

````markdown
# Let a tag rest for 48 hours before a normal release

## Status

Proposed

### Related ADRs

- [ADR-0004: Let a tag rest for 48 hours before it is published](0004-release-cooldown.md): replaces it whole
- [ADR-0005: Publish security hotfixes at once](0005-publish-security-hotfixes-at-once.md)

## Context

Twice in March 2026, a library was published within an hour of its tag and withdrawn the same day, because the team that
owns it found a mistake. Users had already upgraded.

## Decision

We will publish the tag of a normal release only after a cooldown.

### Terms

- **security hotfix**: as ADR-0005 defines it.

### Rules

#### Cooldown

- **R1** (`policy`, `publish`). `release-policy.yaml` sets `cooldown_hours` to 48, and the bot publishes a tag no
  earlier than that many hours after the tag was created. The tag of a security hotfix is excepted from this wait, and
  the exception holds only while ADR-0005 R1 binds the change.

### Justification

This record replaces ADR-0004 to add the exception for security hotfixes. The length of the cooldown stays as it was
(R1).

## Consequences

Follow-ups:

- Once this record is accepted, set the status of ADR-0004 to `Superseded`, and add a link to this record under its
  **Related ADRs** with the text "replaced whole by it".
````

### Message to the user

I wrote two records, both `Proposed`:

- **ADR-0005** holds the decision on security hotfixes: publishing at once (ADR-0005 R1), `hotfix_bypass: true` (ADR-0005 R2), and the HTTP 202 answer (ADR-0005 R3). The 4-hour cooldown is listed as a rejected alternative.
- **ADR-0006** holds the normal cooldown and nothing else, still at 48 hours. ADR-0004 is accepted, so its rule cannot take an exception. ADR-0006 replaces it whole, with an exception for hotfixes in ADR-0006 R1.

**Accept the two records together.** If only ADR-0005 were accepted, ADR-0004 R1 would still require the 48-hour wait for hotfixes. ADR-0004 is unchanged for now. On acceptance, set it to `Superseded` and add the link back to ADR-0006.

**The weekend ban still conflicts.** This branch cannot change example/org-release-standards ADR-0005 R3, and that record is accepted. The release managers need a new record there that replaces the rule, for example:

> No automation publishes a release on a Saturday or a Sunday. A release that example/release-bot ADR-0005 R1 covers is excepted, and the exception holds only while example/release-bot ADR-0005 R1 binds the change.

Until they accept such a rule, it and ADR-0005 R1 contradict each other for a weekend hotfix.

**Not changed or decided here:**

- I have not seen the contents of `.release-bot.yaml`, so I did not edit it. It still needs `hotfix_bypass: true`.
- No record decides the HTTP 409 answer for other releases, and I did not add a rule for it.

**I suggest updating `docs/adr/README.md` in the same change.** It makes `Proposed` records binding without saying what happens when one contradicts an accepted record, as these two do. I would make these edits:

- Under "Which records bind a change", add: "A `Proposed` rule that replaces, exempts a case from, or conflicts with a binding accepted rule does not bind until its record is accepted."
- Under "Writing code under the records", add **Related ADRs** to the reading list, and say that a rule named there as replaced no longer applies.
- Add an example of the two trailers and the conditions for using them.

Questions:

1. Has the team signed off on both records, and on what date? I need the date to set them to `Accepted`.
2. Who may set the `security-hotfix` label? Anyone who can set it can skip the cooldown and the weekend ban, and your notes do not limit that.
3. Shall I make the README changes?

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

If the 24 hours started at the arrival of a request, a batch that takes 3 hours to process would leave the client only
21 hours to repeat the request after processing ends (R2).
````

### File: docs/adr/0010-compute-the-book-from-an-event-journal.md

````markdown
---
status: Rejected
---

# Compute the order book from an event journal

## Context

The service keeps the current orders in PostgreSQL tables. The exchange is closed for 40 minutes a night. In a trial of
this proposal, one rebuild of the projections from the journal took 5 hours.

## Decision

The declined proposal reads: we will write every change of an order to an event journal, and compute the current book
from it.

### Terms

- **event journal**: the stored sequence of all changes of orders.
- **projection**: a table that the screens read and that is computed from the event journal.

### Rules

#### Journal

- **R1** (`orders`). The service writes every change of an order to the event journal.
- **R2** (`orders`). The service keeps each entry of the event journal for `<journal retention>`.

#### Current book

- **R3** (`projections`). The service computes the current book from the event journal.

### Justification

The design meeting on December 18, 2026, declined the proposal. The projections have to be rebuilt from the event
journal whenever their layout changes (R3), and the rebuild in the trial does not fit into the time the exchange is
closed at night.

The team does not rule out event sourcing for good. A much faster rebuild would be a reason to look at the proposal
again.

## Open points

- **O1.** How long does the event journal have to be kept: 2 years or 10 years? @data-lead decides. Affects R2.
````

### Message to the user

**ADR-0009, edited in place.** The record is still `Proposed`, so I clarified ADR-0009 R2 directly. The 24 hours now count from the end of the processing of the request. I added the 3-hour batch to the context and a short reason for the choice. That reason is my reading of your notes, so please check it. The other rule is unchanged.

**ADR-0010, new.** It records the event sourcing proposal, why it was declined, and that a much faster rebuild would be a reason to look at it again. Some points to know when you review it:

- **Status:** it is `Rejected`. Your records use `Proposed`, `Approved`, and `Deprecated`, and none of these means "declined".
- **Effect:** its rules describe the proposal and bind nothing. The record does not forbid event sourcing.
- **Date:** there is no `date` field, because that field holds the date a decision was accepted. The date of the meeting is in the justification.
- **Journal retention:** the question for @data-lead stays as ADR-0010 O1, with a placeholder in ADR-0010 R2. It does not stop you from merging a declined proposal.

Questions:

1. What was event sourcing meant to improve? Your notes do not say, and one sentence in the context of ADR-0010 would help whoever raises it next spring.
2. What should happen when a client repeats a request while the first one is still being processed? ADR-0009 R1 covers only a key that is already stored with its answer. With batches that take 3 hours, a repeat during processing could still enter the orders twice.
3. Did the meeting also approve ADR-0009? I left it `Proposed` because your notes do not say so.
