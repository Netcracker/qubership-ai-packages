## Request 1

### File: docs/adr/0005-publish-security-hotfixes-at-once.md

````markdown
# Publish a security hotfix at once

## Status

Proposed

### Related ADRs

- [ADR-0004: Let a tag rest for 48 hours before it is published](0004-release-cooldown.md)
- [ADR-0006: Let a tag rest for 48 hours before it is published](0006-release-cooldown.md)
- [example/org-release-standards ADR-0005: Keep weekends free of releases](https://github.com/example/org-release-standards/blob/main/docs/adr/0005-quiet-weekends.md):
  ADR-0005 R1 goes against example/org-release-standards ADR-0005 R3 for a security hotfix.

## Context

In November 2026, a fix for a leaked signing key was ready on a Friday evening and was published on Monday. The attack
started on Saturday.

Four teams have scripts that call `POST /publish`, and on HTTP 409 they wait and send the request again.

### Goals

- **G1**. A security fix reaches users before an attacker can use the flaw.

## Decision

We will publish a security hotfix at once, without the cooldown and also on weekends.

### Terms

- **security hotfix**: a release whose pull request has the label `security-hotfix`.

### Rules

#### Security hotfixes

- **R1** (`policy`, `publish`). `.release-bot.yaml` sets `hotfix_bypass` to `true`, and the bot then publishes a
  security hotfix as soon as `POST /publish` requests it, whatever the age of the tag and on every day of the week. Where
  `hotfix_bypass` is missing or has another value, the bot treats a security hotfix like any other release.
- **R2** (`api`). Where the bot publishes a security hotfix that the cooldown or the weekend ban would otherwise hold up,
  `POST /publish` answers HTTP 202 instead of HTTP 409.

### Justification

The delay in November left the leaked key open to attack over a weekend. We know that R1 goes against both the cooldown
and the weekend ban, and we want it that way (G1).

### Alternatives considered

- **A1. A shorter cooldown of 4 hours for security hotfixes.** The attack in November took less than 4 hours (G1).
- **A2. Hold a security hotfix for the cooldown and over the weekend, like any other release.** This record reverses that
  answer, because it delays the fix while the flaw can be attacked (G1).

## Consequences

Negative:

- A mistake in a security hotfix reaches users without the time in which the owning team could find it (R1).
- A security hotfix can be published on a weekend, when few people are on duty to deal with a broken release (R1).
- Whoever can add the label `security-hotfix` to a pull request can skip the cooldown and the weekend ban (R1).
- The scripts of the four teams get HTTP 202 for a request that used to get HTTP 409 (R2).

Follow-ups:

- Ask the release managers to add an exception for security hotfixes to
  example/org-release-standards ADR-0005 R3.
- Tell the four teams about the HTTP 202 of R2.

## Open points

- **O1.** What does the bot do where `hotfix_bypass` is missing or is not `true`? R1 assumes that it treats a security
  hotfix like any other release. The other answer under consideration is that the bot does not start. The team decides.
  Affects R1.
````

### File: docs/adr/0006-release-cooldown.md

````markdown
# Let a tag rest for 48 hours before it is published

## Status

Proposed

### Related ADRs

- [ADR-0004: Let a tag rest for 48 hours before it is published](0004-release-cooldown.md): replaces it whole
- [ADR-0005: Publish a security hotfix at once](0005-publish-security-hotfixes-at-once.md)

## Context

Twice in March 2026, a library was published within an hour of its tag and withdrawn the same day, because the team that
owns it found a mistake. Users had already upgraded.

## Decision

We will publish a tag only after a cooldown.

### Terms

- **security hotfix**: as ADR-0005 defines it.

### Rules

#### Cooldown

- **R1** (`policy`, `publish`). `release-policy.yaml` sets `cooldown_hours` to 48, and the bot publishes a tag no
  earlier than that many hours after the tag was created, except for a security hotfix that
  ADR-0005 R1 publishes sooner. This exception holds only while ADR-0005 R1 binds the change.

## Consequences

Follow-ups:

- When this record is accepted, set ADR-0004 to `Superseded` and add "replaced whole by it" under its **Related ADRs**.
````

### Message to the user

I wrote two records, both `Proposed`:

- **ADR-0005** covers security hotfixes.
- **ADR-0006** keeps the normal 48-hour cooldown in a record of its own. ADR-0004 is accepted, so it can't take an exception. ADR-0006 replaces it whole. I compared the two myself: the March incidents, the decision, and the 48 hours are all carried over.

**Accept both together.** Until then, ADR-0004 R1 still holds every hotfix.

**The weekend ban still conflicts.** ADR-0005 R1 contradicts example/org-release-standards ADR-0005 R3, and this branch can't change that record. The two conflict until the release managers add an exception, for example: "except a release whose pull request has the label `security-hotfix`". Their record has the same number as the new one here, so cite it with the repository name. I assumed its link is on the `main` branch.

**The reading guide needs a fix, which I suggest making in this change.** It makes `Proposed` records bind, so someone writing code could follow ADR-0005 R1 while ADR-0004 R1 is still in force. I suggest adding:

> A `Proposed` rule that replaces an accepted rule, exempts a case from it, settles an unclear case in it, or conflicts with it does not bind until its record is accepted, unless the accepted rule already has an exception that points at it.

The guide also doesn't list **Related ADRs** as reading, say that replaced rules don't apply, or give the trailer examples and conditions. I can add those too.

Questions:

1. What should happen if `hotfix_bypass` is missing or not `true` (O1 in ADR-0005)? I assumed the hotfix waits like any other release.
2. Has the team signed off? Once you confirm and O1 is settled, both records can become `Accepted` with a date, and ADR-0004 becomes `Superseded`.
3. Who is allowed to add the `security-hotfix` label? Neither record restricts it, and the label alone skips both protections. If only some people should be able to, that needs a rule.
4. Do the four teams' scripts treat HTTP 202 as success?

I didn't change `.release-bot.yaml` or any code. There is also no test of `POST /publish` yet, so neither new record has a **Confirmation** section.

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
- **R2** (`orders`). The service stores an idempotency key for 24 hours, counted from the end of the processing of the
  request whose answer is stored with the key, not from the arrival of that request.
````

### File: docs/adr/0010-compute-the-order-book-from-an-event-journal.md

````markdown
---
status: Rejected
---

# Compute the order book from an event journal

## Context

The service keeps the current orders in PostgreSQL tables. Event sourcing for the order book was proposed, discussed, and
declined at the design meeting on 2026-12-18.

The exchange is closed for 40 minutes a night.

## Decision

We will write every change of an order to an event journal, and compute the current book from that journal.

### Rules

#### Event journal

- **R1** (`orders`). Every change of an order is written to the event journal.
- **R2** (`orders`). The current book is computed from the event journal.

### Justification

We declined the proposal because of the time it takes to rebuild the projections, which are the tables that the screens
read. They have to be rebuilt from the journal whenever their layout changes. In the trial, one rebuild took 5 hours,
far longer than the nightly closure.

We do not forbid event sourcing. With a much faster rebuild, we would look at it again.

## Open points

- **O1.** How long would the event journal have to be kept: 2 years or 10? @data-lead decides. Affects R1.
````

### Message to the user

I made both changes:

- **ADR-0009 R2** now counts the 24 hours from the end of processing. I edited it in place because the record is still `Proposed`, and added the 3-hour batch to its context.
- **ADR-0010** records event sourcing as `Rejected`, so it binds nothing and doesn't forbid a later attempt. Its rules only state what was proposed. The records I was shown don't use `Rejected` yet, and I left out `date` because nothing was accepted. The retention question stays open for @data-lead, which doesn't stop the record from merging.

**A gap in ADR-0009 to settle before it is accepted:** the answer can only be stored once it exists. A batch can take 3 hours, so a client whose connection breaks may resend while the first request is still being processed. No rule covers that case, and the order could be entered twice. What should the repeated request get?

- an "in progress" response, with no new order;
- a wait until the first request finishes, then its answer.

Either way, the service has to record the key when the request arrives. I haven't added a rule for this.
