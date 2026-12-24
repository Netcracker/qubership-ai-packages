## Request 1

### File: docs/adr/0005-publish-security-hotfixes-at-once.md

````markdown
# Publish a security hotfix at once

## Status

Proposed

### Related ADRs

- [ADR-0004: Let a tag rest for 48 hours before it is published](0004-release-cooldown.md)
- [ADR-0006: Let a tag rest for 48 hours before it is published, unless it is a security
  hotfix](0006-cooldown-for-ordinary-releases.md)
- [example/org-release-standards ADR-0005: Keep weekends free of
  releases](https://github.com/example/org-release-standards/blob/HEAD/docs/adr/0005-quiet-weekends.md)

## Context

In November 2026, a fix for a leaked signing key was ready on a Friday evening and was published on Monday. The attack
started on Saturday. Two rules hold up such a fix: the cooldown of ADR-0004 R1 and the weekend ban of
example/org-release-standards ADR-0005 R3.

## Decision

We will publish a security hotfix at once, without a cooldown and on any day of the week.

### Terms

- **hotfix release**: a release whose pull request has the label `security-hotfix`. A release that fixes a
  vulnerability but whose pull request lacks the label is not a hotfix release.

### Rules

#### Publishing

- **R1** (`publish`). While `.release-bot.yaml` sets `hotfix_bypass` to `true`, the bot publishes a hotfix release as
  soon as it receives `POST /publish` for its tag. No cooldown and no day of the week delays the hotfix release.
- **R2** (`policy`). `.release-bot.yaml` sets `hotfix_bypass` to `true`.

#### Answer to the client

- **R3** (`api`). `POST /publish` answers HTTP 202 for a hotfix release that R1 publishes on a Saturday or a Sunday, or
  while its tag is younger than the `cooldown_hours` of `release-policy.yaml`.

### Alternatives considered

- **A1. Give hotfixes a shorter cooldown of 4 hours.** Rejected by R1: the attack in November took less than 4 hours.

## Consequences

Negative:

- A mistake in a hotfix release reaches users without a cooldown to catch it, and possibly on a weekend, when few people
  are on duty (R1). We accept this risk so that a fix is not held up while an attack is under way.
- Clients that got HTTP 409 for a release that had to wait get HTTP 202 if it is a hotfix release (R3). Four teams have
  scripts that wait and ask again when they get HTTP 409.

Follow-ups:

- In example/org-release-standards, the release managers replace example/org-release-standards ADR-0005 R3 with a rule
  that exempts hotfix releases.
- The four teams check that their scripts treat HTTP 202 from `POST /publish` as success.

## Open points

- **O1.** What does the bot do with a hotfix release when `hotfix_bypass` is `false` or missing? R1 assumes that the
  setting switches the bypass on, so that without `true` the hotfix release waits like any other release. The other
  answer is that the bot reports a configuration error and publishes nothing. The team that maintains the bot decides.
  Affects R1 and R3.
````

### File: docs/adr/0006-cooldown-for-ordinary-releases.md

````markdown
# Let a tag rest for 48 hours before it is published, unless it is a security hotfix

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

- **hotfix release**: as ADR-0005 defines it.

### Rules

#### Cooldown

- **R1** (`policy`, `publish`). `release-policy.yaml` sets `cooldown_hours` to 48, and the bot publishes a tag no
  earlier than that many hours after the tag was created, except the tag of a hotfix release that ADR-0005 R1 publishes
  at once. This exception holds only while ADR-0005 R1 binds the change.

### Justification

ADR-0004 R1 has no exception for a hotfix release, and an accepted record cannot take one. This record therefore
replaces ADR-0004. It keeps the length of the cooldown, because the reason for it still holds for every other release.

## Consequences

Follow-ups:

- When this record is accepted, set the status of ADR-0004 to `Superseded`, and add this record to its **Related ADRs**
  with the text "replaced whole by it".
````

### Message to the user

I wrote two records, both `Proposed`:

- **ADR-0005** holds the hotfix decision: publish at once, `hotfix_bypass: true`, and HTTP 202. It lists the 4-hour cooldown as a rejected alternative.
- **ADR-0006** is the normal cooldown, still 48 hours and in a record of its own. ADR-0004 is accepted, so it can't take an exception. ADR-0006 therefore replaces it whole and adds the exception for hotfixes.

I did not change ADR-0004, `.release-bot.yaml`, or any code.

**Before you accept them**

- Accept ADR-0005 and ADR-0006 together. Until then, ADR-0004 R1 still applies to hotfixes. On acceptance, ADR-0004 becomes `Superseded` and gets a link to ADR-0006.
- example/org-release-standards ADR-0005 R3 conflicts with ADR-0005 R1, and this branch can't change it. The release managers need to replace it with a rule that exempts releases labeled `security-hotfix`. The two rules conflict until they do.
- The four teams should check that their scripts treat HTTP 202 as success. ADR-0005 lists this as a follow-up.

**Questions**

1. What should the bot do when `hotfix_bypass` is `false` or missing? I assumed that a hotfix then waits like any other release. This is ADR-0005 O1, and it blocks acceptance of ADR-0005.
2. Has the team signed off on both records, and on what date? I need the date to mark them `Accepted`.
3. Who may set the `security-hotfix` label? As written, anyone who can label a pull request can skip the cooldown and the weekend ban. If you want a limit, it needs a rule in ADR-0005.
4. May I update `docs/adr/README.md` in the same change? It says that every `Proposed` record binds, which would make ADR-0005 and ADR-0006 compete with ADR-0004 right away. I would add:
   - A `Proposed` rule that replaces or conflicts with an accepted rule does not bind until it is accepted.
   - A rule that its own record names as replaced no longer applies.
   - **Related ADRs** joins the list of sections to read.
   - Citations never use ranges, and goals, premises, and open points are cited the same way as rules.
   - The `Implements` and `Defers` trailers get examples and the conditions for using them.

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
- **R2** (`orders`). The service stores the idempotency key of an order request until 24 hours after the processing of
  that request ends.

### Justification

A request with a large batch of orders can take 3 hours to process. If the 24 hours started when the request arrived,
the key of such a request would be gone 21 hours after its processing ended (R2).
````

### File: docs/adr/0010-event-sourcing-for-the-order-book.md

````markdown
---
status: Rejected
---

# Compute the order book from an event journal

## Context

The service keeps the current orders in PostgreSQL tables. Event sourcing was proposed for the order book instead.

The exchange is closed for 40 minutes a night. In a trial of the proposal, one rebuild of the projections took 5 hours.

## Decision

We declined this proposal at the design meeting on December 18, 2026: "We will write every change of an order to an
event journal, and compute the current book from it."

### Terms

- **projection**: a table that the screens read and that is computed from the event journal.

### Rules

The declined proposal consisted of these rules. They bind nothing.

#### Event journal

- **R1** (`orders`). The service writes every change of an order to the event journal.
- **R2** (`orders`). The service computes the current book from the event journal.

### Justification

The projections have to be rebuilt from the journal whenever their layout changes, and a rebuild does not fit into the
time when the exchange is closed.

We did not rule out event sourcing for good. A much faster rebuild would be a reason to look at it again.

## Open points

- **O1.** How long would the event journal have to be kept: 2 years or 10 years? @data-lead decides. The question was
  still open when the proposal was declined. Affects R1.
````

### Message to the user

Both points from the December 18 meeting are on record.

- **ADR-0009 R2** now says that a key is stored until 24 hours after the processing of its request ends. ADR-0009 is still `Proposed`, so I corrected the rule in place and kept its number. I added the 3-hour batch as the reason.
- **ADR-0010** is new and records event sourcing as `Rejected`, with the trial result and the reason you declined it. It binds nothing, so it does not forbid event sourcing, and it names a much faster rebuild as the reason to look again. How long to keep the journal stays in it as an unanswered question for @data-lead, which does not stop the record from merging.

`Rejected` is a new status in this repository, because no existing record was declined. I left out the `date` field, which is for the date a decision was accepted. The meeting date is in the text.

**One question on ADR-0009:** what should happen when a client repeats a request while the first one is still being processed? With batches that take up to 3 hours, a connection can break long before there is an answer to store. ADR-0009 R1 covers only a key that is already stored, and the record does not say when storing begins. The repeated request could wait for the first answer, or get an error that says the request is still in progress. Once you decide, I can add it to ADR-0009 as a rule.
