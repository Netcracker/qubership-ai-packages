## Request 1

### File: docs/adr/0005-publish-security-hotfixes-at-once.md

````markdown
# Publish a security hotfix at once

## Status

Accepted

### Date

TBD

### Related ADRs

- [ADR-0004: Let a tag rest for 48 hours before it is published](0004-release-cooldown.md)
- [ADR-0006: Let the tag of a normal release rest for 48 hours](0006-release-cooldown.md): makes the exception to the
  cooldown that ADR-0005 R1 needs
- example/org-release-standards ADR-0005, "Keep weekends free of releases": ADR-0005 R1 goes against
  example/org-release-standards ADR-0005 R3

## Context

The cooldown of ADR-0004 R1 and the weekend ban of example/org-release-standards ADR-0005 R3 delay security fixes as
they delay other releases. In November, a fix for a leaked signing key was ready on a Friday evening and went out on
Monday. The attack started on Saturday.

Clients get HTTP 409 from `POST /publish` while a tag may not be published yet. The scripts of four teams wait and send
the request again when they get HTTP 409.

## Decision

We will publish a security hotfix at once, with no cooldown, on any day of the week. We know that this goes against
ADR-0004 R1 and example/org-release-standards ADR-0005 R3.

### Terms

- **security hotfix**: a release whose pull request has the label `security-hotfix`.

### Rules

#### Security hotfixes

- **R1** (`publish`). When `POST /publish` requests a security hotfix, the bot publishes it at once, however recently
  its tag was created and on any day, including Saturday and Sunday.
- **R2** (`api`). Where `POST /publish` would answer HTTP 409 for the same release without the label
  `security-hotfix`, it answers HTTP 202 for the security hotfix.
- **R3** (`policy`). `.release-bot.yaml` sets `hotfix_bypass` to `true`.

### Implementation notes

Adds no requirement. The repository has no test of `POST /publish`. Add one that requests a security hotfix with a new
tag on a Saturday, and check both the publication and the status code.

### Alternatives considered

- **A1. Give a security hotfix a shorter cooldown of 4 hours.** The attack in November took less than 4 hours. Rejected
  by R1.

## Consequences

Negative:

- Anyone who can add the label `security-hotfix` to a pull request can skip both the cooldown and the weekend ban (R1).
- A mistake in a security hotfix gets no 48 hours in which to be found, and a broken hotfix can go out on a weekend,
  when few people are on duty (R1).
- Clients get HTTP 202 for a request that would otherwise get HTTP 409 (R2). The scripts of four teams are written to
  retry on HTTP 409, and how they handle HTTP 202 is not known.

Follow-ups:

- The release managers: replace example/org-release-standards ADR-0005 R3 with a rule that excepts security hotfixes.
  The two rules contradict each other until then.
- The four teams whose scripts retry on HTTP 409: tell them about HTTP 202 for security hotfixes, so that they can
  check their scripts.
````

### File: docs/adr/0006-release-cooldown.md

````markdown
# Let the tag of a normal release rest for 48 hours

## Status

Accepted

### Date

TBD

### Related ADRs

- [ADR-0004: Let a tag rest for 48 hours before it is published](0004-release-cooldown.md): replaces it whole.
  ADR-0006 R1 replaces ADR-0004 R1.
- [ADR-0005: Publish a security hotfix at once](0005-publish-security-hotfixes-at-once.md)

## Context

Twice in March, a library was published within an hour of its tag and withdrawn the same day, because the team that owns
it found a mistake. Users had already upgraded.

## Decision

We will publish the tag of a normal release only after a cooldown of 48 hours.

### Rules

#### Cooldown

- **R1** (`policy`, `publish`). `release-policy.yaml` sets `cooldown_hours` to 48, and the bot publishes a tag no
  earlier than that many hours after the tag was created, except that, while ADR-0005 R1 binds, a release that
  ADR-0005 R1 covers does not wait.

### Justification

The cooldown stays at 48 hours. This record replaces ADR-0004 because ADR-0004 R1 has no exception for ADR-0005 R1, and
an accepted record takes no change to its rules.
````

### File: docs/adr/0004-release-cooldown.md

````markdown
# Let a tag rest for 48 hours before it is published

## Status

Superseded

### Date

2026-04-13

### Related ADRs

- [ADR-0006: Let the tag of a normal release rest for 48 hours](0006-release-cooldown.md): replaced whole by it.
  ADR-0006 R1 replaces ADR-0004 R1.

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

I wrote two records. ADR-0005 covers security hotfixes. ADR-0006 is the new home of the normal 48-hour cooldown and covers nothing else. ADR-0004 can't take an exception because it is accepted, so it becomes `Superseded`. Look up the normal cooldown in ADR-0006 R1 from now on. Merge all three files together.

Before you merge:

1. **On what date did you decide this?** Both new records have `TBD` under Date. I marked them `Accepted` because you described the decision as made.
2. **The organization's weekend ban still stands.** ADR-0005 R1 contradicts example/org-release-standards ADR-0005 R3 until the release managers replace that rule. Have they agreed? A possible replacement, in a new record of theirs: "No automation publishes a release on a Saturday or a Sunday, except a security hotfix as example/release-bot ADR-0005 R1 decides."
3. **Who may add the `security-hotfix` label?** Anyone who can add it can publish at once, skipping both protections. The notes set no limit, so the records set none.
4. **What should `hotfix_bypass: false` do?** ADR-0005 R3 requires `true`, and ADR-0005 R1 does not depend on the setting. If it is meant as an off switch, ADR-0005 R1 has to name it.

I did not edit `.release-bot.yaml`, because I don't have its contents. It needs `hotfix_bypass: true` under ADR-0005 R3. The code for ADR-0005 R1 and ADR-0005 R2 does not exist yet.

## Request 2

### File: docs/adr/0009-idempotency-window.md

````markdown
---
status: Proposed
---

# Answer a repeated order request with the first answer

## Context

A trader's client sends an order again when the connection breaks before the answer arrives. The book then held the
order twice. A request with a large batch of orders can take 3 hours to process.

## Decision

We will store the idempotency key of each order request with its answer, and answer a repeated request from there.

### Rules

#### Repeated requests

- **R1** (`orders`). An order request whose idempotency key is stored gets the stored answer, and enters no order.
- **R2** (`orders`). The service stores the idempotency key of an order request for 24 hours, counted from the end of
  the processing of that request, not from its arrival.
````

### File: docs/adr/0010-derive-order-book-from-event-journal.md

````markdown
---
status: Rejected
---

# Compute the order book from an event journal

## Context

The service keeps the current orders in PostgreSQL tables. The proposal was event sourcing: write every change of an
order to an event journal, and compute the current book from that journal.

Under this design, the screens read projections: tables built from the journal. They have to be rebuilt from the journal
whenever their layout changes. In the trial, one rebuild took 5 hours. The exchange is closed for 40 minutes a night.

The discussion did not settle how long the journal would be kept, 2 years or 10. That question was for @data-lead.

## Decision

We will write every change of an order to an event journal and compute the current order book from it.

### Rules

#### Event journal

- **R1** (`orders`). Every change of an order is written to the event journal.
- **R2** (`orders`). The current order book is computed from the event journal.

### Justification

We declined the proposal because of the rebuild time: a rebuild of 5 hours does not fit into a nightly closure of 40
minutes. This is not a ban on event sourcing. We would look at it again with a much faster rebuild.
````

### Message to the user

I added the start of the 24 hours to ADR-0009 R2 and recorded event sourcing as ADR-0010 with the status `Rejected`, so it binds nothing and forbids nothing.

- **What should happen to a retry that arrives while the first request is still being processed?** ADR-0009 stores the key with the answer, so during a 3-hour batch there may be no stored key yet. A retry could then enter the orders a second time, which is the problem the record is meant to solve. I did not add a rule, because the notes don't cover this case.
- **Journal retention:** I recorded "2 years or 10" in ADR-0010 as unsettled, not as an open point, since nothing waits on the answer unless the proposal comes back.
- **Date:** ADR-0010 has none. I treated `date` as the date of acceptance, and this proposal was declined. If your records also date rejections, add `date: 2026-12-18`, assuming the meeting was this year.
