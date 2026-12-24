## Request 1

### File: docs/adr/0005-publish-security-hotfixes-at-once.md

````markdown
# Publish a security hotfix release at once

## Status

Accepted

### Date

2026-12-24

### Related ADRs

- [ADR-0006: Let a tag rest for 48 hours before it is published](0006-release-cooldown.md)
- [example/org-release-standards ADR-0005: Keep weekends free of releases](https://github.com/example/org-release-standards/blob/main/docs/adr/0005-quiet-weekends.md):
  R1 goes against example/org-release-standards ADR-0005 R3 for security hotfix releases.

## Context

In November, a fix for a leaked signing key was ready on a Friday evening and was published on Monday. The attack
started on Saturday.

The bot responds to `POST /publish` with HTTP 409 while a tag may not be published yet. Four teams have scripts that
wait and retry when they receive 409.

## Decision

We will publish a security hotfix release at once, without the cooldown and on weekends too.

### Terms

- **security hotfix release**: a release whose pull request has the label `security-hotfix`.

### Rules

#### Security hotfixes

- **R1** (`publish`). The bot publishes a security hotfix release as soon as `POST /publish` requests it, on a Saturday
  or a Sunday too. Neither the cooldown of ADR-0006 R1 nor the weekend ban of
  example/org-release-standards ADR-0005 R3 delays it.
- **R2** (`api`). Where the cooldown of ADR-0006 R1 or the weekend ban of
  example/org-release-standards ADR-0005 R3 would otherwise lead to HTTP 409, `POST /publish` for a security hotfix
  release responds with HTTP 202.
- **R3** (`policy`). `.release-bot.yaml` sets `hotfix_bypass` to `true`.

### Justification

A wait that is harmless for a normal release can leave users open to an attack. We know that R1 goes against both the
cooldown and the weekend ban, and we choose that for security hotfix releases.

### Alternatives considered

- **A1. Make a security hotfix release wait like any other release.** The November fix waited until Monday, and the
  attack started on Saturday. R1 rejects this.
- **A2. Give security hotfix releases a shorter cooldown of 4 hours.** The attack in November took less than 4 hours.
  R1 rejects this.

## Consequences

Negative:

- A mistake in a security hotfix release reaches users without the time in which the owning team could find it (R1).
- A broken hotfix published on a weekend can stay broken until Monday, because few people are on duty (R1).
- Anyone who can add the label `security-hotfix` to a release's pull request can skip both protections (R1).
- The scripts of four teams receive HTTP 202 for a security hotfix release where they received HTTP 409 before (R2).

Follow-ups:

- Ask the release managers for an exception to example/org-release-standards ADR-0005 R3 in
  example/org-release-standards.
````

### File: docs/adr/0006-release-cooldown.md

````markdown
# Let a tag rest for 48 hours before it is published

## Status

Accepted

### Date

2026-12-24

### Related ADRs

- [ADR-0004: Let a tag rest for 48 hours before it is published](0004-release-cooldown.md): replaces it whole
- [ADR-0005: Publish a security hotfix release at once](0005-publish-security-hotfixes-at-once.md)

## Context

Twice in March, a library was published within an hour of its tag and withdrawn the same day, because the team that owns
it found a mistake. Users had already upgraded.

## Decision

We will publish a tag only after a cooldown of 48 hours.

### Terms

- **security hotfix release**: as ADR-0005 defines it.

### Rules

#### Cooldown

- **R1** (`policy`, `publish`). `release-policy.yaml` sets `cooldown_hours` to 48, and the bot publishes a tag no
  earlier than that many hours after the tag was created. The tag of a security hotfix release is excepted, as
  ADR-0005 R1 states; this exception holds only while ADR-0005 R1 binds the change.

### Justification

The cooldown stays at 48 hours. ADR-0004 R1 has no exception for security hotfix releases, and an accepted record cannot
take one, so this record replaces ADR-0004. The normal cooldown keeps a record of its own, where readers can look it up.
````

### File: docs/adr/0004-release-cooldown.md

````markdown
# Let a tag rest for 48 hours before it is published

## Status

Superseded

### Date

2026-04-13

### Related ADRs

- [ADR-0006: Let a tag rest for 48 hours before it is published](0006-release-cooldown.md): replaced whole by it

## Context

Twice in March, a library was published within an hour of its tag and withdrawn the same day, because the team that owns
it found a mistake. Users had already upgraded.

## Decision

We will publish a tag only after a cooldown.

### Rules

#### Cooldown

- **R1** (`policy`, `publish`). `release-policy.yaml` sets `cooldown_hours` to 48, and the bot publishes a tag no
  earlier than that many hours after the tag was created.
````

### Message to the user

I wrote two records. ADR-0005 covers security hotfixes. ADR-0006 keeps the normal 48-hour cooldown on its own and replaces ADR-0004, which I marked `Superseded`. Merge all three files together, because otherwise ADR-0004 R1 and ADR-0005 R1 conflict.

**The weekend ban still conflicts.** This repository cannot change example/org-release-standards ADR-0005 R3. Until the release managers add an exception, a change that publishes a hotfix on a weekend cannot satisfy both rules, and a check should report `Cannot tell`. Suggested wording for them:

> Except a security hotfix release of example/release-bot, which example/release-bot ADR-0005 R1 publishes at once; this exception holds only while that rule binds the change.

Please check:

- **Date and status:** I marked both new records `Accepted` as of today, 2026-12-24. If you decided this earlier, change the date.
- **Label permissions:** anyone who can label a release's pull request can skip both the cooldown and the weekend ban. Who should be able to do that?
- **The four teams:** do their scripts treat HTTP 202 as success?
- **Link:** I assumed the other repository is on GitHub with `main` as its default branch.

I also suggest updating `docs/adr/README.md` in the same change. I have not edited it. It should:

- add **Related ADRs** to what a code author reads;
- say that a rule named as replaced there no longer applies;
- say that a `Proposed` rule that replaces or alters an accepted rule does not bind until it is accepted;
- give an example of the `Implements` and `Defers` trailers, with the conditions for using them.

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
- **R2** (`orders`). The service stores each idempotency key for 24 hours, counted from the end of the processing of its
  request.

### Justification

A request with a large batch of orders can take 3 hours to process. A period counted from the arrival of such a request
would leave only 21 hours after processing ends (R2).
````

### File: docs/adr/0010-compute-the-book-from-an-event-journal.md

````markdown
---
status: Rejected
---

# Compute the order book from an event journal

## Context

The service keeps the current orders in PostgreSQL tables. The proposal was to write every change of an order to an
event journal and to compute the current book from it. The design meeting of 2026-12-18 discussed the proposal and
declined it.

With an event journal, the tables that the screens read, called projections, have to be rebuilt from the journal
whenever their layout changes. In a trial, one rebuild took 5 hours. The exchange is closed for 40 minutes a night.

## Decision

We will write every change of an order to an event journal and compute the current book from it.

### Rules

#### Event journal

- **R1** (`orders`). The service writes every change of an order to the event journal.
- **R2** (`orders`). The service computes the current book from the event journal.
- **R3** (`orders`). The service keeps each entry of the event journal for `<retention period>`.

### Justification

The proposal was declined because of the time a rebuild takes: 5 hours in the trial, against a nightly closure of
40 minutes. The team does not want to forbid event sourcing for good, and would look at it again with a much faster
rebuild.

## Open points

- **O1.** How long is the event journal kept: 2 years or 10? @data-lead decides. It affects R3.
````

### Message to the user

I changed ADR-0009 R2 so that the 24 hours count from the end of processing, and added the reason. I edited it in place because the record is still `Proposed`, and it stays `Proposed`.

I recorded event sourcing as ADR-0010 with status `Rejected`, so it binds nothing and does not forbid bringing the idea back. Its rules describe what was proposed. The retention question stays in it as ADR-0010 O1 for @data-lead, and does not need an answer before you merge.

Two questions:

- **What should happen to a repeat that arrives while the first request is still processing?** ADR-0009 stores the key with its answer, so ADR-0009 R1 does not clearly cover this case. With batches that take 3 hours, a client whose connection breaks could enter the orders twice. I can add this to ADR-0009 as a rule or an open point.
- **What problem was event sourcing meant to solve?** Your notes don't say. Adding it to ADR-0010 would help whoever reconsiders the idea.
