## Request 1

### File: docs/adr/0005-normal-release-cooldown.md

````markdown
# Let a tag rest for 48 hours before it is published

## Status

Proposed

### Related ADRs

- [ADR-0004: Let a tag rest for 48 hours before it is published](0004-release-cooldown.md): replaces it whole
- [ADR-0006: Publish a security hotfix at once](0006-publish-security-hotfixes-at-once.md)

## Context

Twice in March 2026, a library was published within an hour of its tag and withdrawn the same day, because the team that
owns it found a mistake. Users had already upgraded.

## Decision

We will publish a tag only after a cooldown, unless the release is a security hotfix.

### Rules

#### Cooldown

- **R1** (`policy`, `publish`). `release-policy.yaml` sets `cooldown_hours` to 48, and the bot publishes a tag no
  earlier than that many hours after the tag was created, except where ADR-0006 R2 publishes the release. This
  exception, not the rest of this rule, holds only while ADR-0006 R2 binds a change.

### Justification

Security hotfixes need an exception to the cooldown, and the accepted ADR-0004 cannot take one. This record keeps the
48 hours and stays about the normal cooldown only.

## Consequences

Follow-ups:

- When this record is accepted, set the status of ADR-0004 to `Superseded` and add "replaced whole by it" for this
  record under the Related ADRs of ADR-0004.
````

### File: docs/adr/0006-publish-security-hotfixes-at-once.md

````markdown
# Publish a security hotfix at once

## Status

Proposed

### Related ADRs

- [ADR-0005: Let a tag rest for 48 hours before it is published](0005-normal-release-cooldown.md)
- [example/org-release-standards ADR-0005](https://github.com/example/org-release-standards/blob/main/docs/adr/0005-quiet-weekends.md)

## Context

In November 2026, a fix for a leaked signing key was ready on a Friday evening and was published on Monday. The attack
started on Saturday.

A new tag waits for a cooldown before the bot publishes it, and the release standards of the organization keep
automation from publishing on weekends. While a tag may not be published yet, `POST /publish` returns HTTP 409. Four
teams have scripts that wait and send the request again when they get that status.

## Decision

We will publish a security hotfix as soon as a client requests it, without waiting for the cooldown, on any day of the
week.

### Terms

- **hotfix release**: a release whose pull request has the label `security-hotfix`.

### Rules

#### Hotfix releases

- **R1** (`policy`, `publish`). `.release-bot.yaml` sets `hotfix_bypass` to `true`. Where the setting is missing or has
  another value, the bot publishes a hotfix release no earlier than it would publish any other release.
- **R2** (`publish`). While `hotfix_bypass` is `true`, the bot publishes a hotfix release as soon as a client requests
  it with `POST /publish`. Neither the cooldown of ADR-0005 R1 nor a Saturday or a Sunday delays it.
- **R3** (`api`). Where R2 publishes a hotfix release at a time when the tag of any other release may not be published
  yet, `POST /publish` returns HTTP 202, not HTTP 409.

### Justification

The delay in November left the leaked key without a fix while the attack was under way. R2 goes against the cooldown and
against example/org-release-standards ADR-0005 R3, and we accept both departures for hotfix releases.

### Alternatives considered

- **A1. Give a hotfix release a shorter cooldown of 4 hours.** The attack in November took less than 4 hours. Rejected
  by R2.

## Consequences

Negative:

- A mistake in a hotfix release can reach users before the team that owns the library finds it (R2).
- A hotfix release can go out on a weekend, when few people are on duty, and a broken one can stay broken until Monday
  (R2).
- Whoever can set the label `security-hotfix` on a pull request can skip both waits (R2).
- Clients get HTTP 202 for a hotfix release where they get HTTP 409 for other releases (R3). This affects the scripts of
  the four teams.

Follow-ups:

- The release managers, in example/org-release-standards: replace ADR-0005 R3 of that repository with a rule that
  exempts the releases published under ADR-0006 R2 of example/release-bot.
- Ask the four teams to check how their scripts handle HTTP 202.

## Open points

- **O1.** What does the bot do with a hotfix release when `hotfix_bypass` is missing or not `true`? R1 assumes that the
  release waits like any other. The other answer under consideration is that the setting stops the start of the bot. The
  team decides. Affects R1.
````

### File: docs/adr/README.md

````markdown
# Architecture decision records

## Layers

- `policy`: `release-policy.yaml` and `.release-bot.yaml`
- `publish`: `internal/publish/`
- `api`: `internal/api/`

`docs/adr/` and `.github/` belong to no layer.

## Which records bind a change

`Proposed` and `Accepted` records bind a change. `Rejected` and `Superseded` records do not.

A rule of a `Proposed` record does not bind in these cases:

- Its record replaces an `Accepted` record whole.
- The rule replaces an `Accepted` rule, in whole or in part.
- The rule exempts a case from, settles an unclear case in, or conflicts with a binding `Accepted` rule that has no
  exception pointing at the `Proposed` rule.

Until the replacing record is accepted, the `Accepted` record and its rules govern in full. An exception that points at
another rule holds only while that rule binds.

## Writing code under the records

Read **Related ADRs**, **Terms**, **Rules**, **Confirmation**, and **Implementation notes** of the records that govern
the code. What no rule states is your choice. A rule that its own record names as replaced under **Related ADRs** does
not apply, and the replacing rule governs instead.

Cite a rule by its record and its number on one line, such as `ADR-0002 R1`, and several rules each with its own
record, such as `ADR-0002 R1, ADR-0002 R2`, never as a range. Cite a rule of another repository as
`example/tag-signer ADR-0003 R1`.

## Trailers

End commit messages and PR descriptions with the two trailers, `Implements` and `Defers`:

```text
Implements: ADR-0006 R2; ADR-0006 R3
Defers: ADR-0006 R1 to #208
```

- `Implements` names the rules that the change brings, with every case of each rule.
- `Defers` names each rule that the change leaves out, and the issue or pull request that will bring it. A rule that the
  change brings only in part goes here.
- A `Defers` target must exist. Where there is none, ask for an issue. Without one, leave the rule out of the trailers
  and say in the description that it waits for a change that has no issue yet.
- Each commit carries the trailers of its own part, and the PR description carries them for the whole change.
- The trailers may name a rule of a `Proposed` record.
- A change that brings no rule and leaves none out, such as a refactoring, has neither trailer.

## Checking a change

Follow "Checking a change" in `.agents/skills/adr-authoring/SKILL.md`.
````

### Message to the user

I wrote two records, both `Proposed`:

- **ADR-0005** keeps the normal 48-hour cooldown in a record of its own and replaces ADR-0004 whole. ADR-0004 is accepted, so it can't take the hotfix exception itself. I compared ADR-0005 R1 with ADR-0004 R1 myself; the only change in what it requires is the exception.
- **ADR-0006** records the hotfix decision.

**Before you merge or build this**

1. **The organization standard conflicts with the decision.** example/org-release-standards ADR-0005 R3 still bans weekend publishing by automation. The release managers need a new record that replaces it, for example: "No automation publishes a release on a Saturday or a Sunday, except a release that example/release-bot ADR-0006 R2 publishes. This exception, not the rest of this rule, holds only while example/release-bot ADR-0006 R2 binds a change." Until then, the two rules conflict.
2. **Accept ADR-0005 and ADR-0006 together.** Until then, ADR-0004 R1 applies in full, so don't ship the bypass early. At acceptance, add the date to both and make the ADR-0004 edits listed in ADR-0005.
3. **I also changed `docs/adr/README.md`.** It made every `Proposed` record binding, so your drafts would have competed with ADR-0004. I added when a `Proposed` rule doesn't bind, plus the missing reading and trailer instructions. The `#208` in the trailer example is illustrative.
4. **The label becomes a security control.** Anyone who can set `security-hotfix` can publish with no cooldown, even on a weekend. If only certain people should be able to, tell me who, and I'll add it.

**Question (ADR-0006 O1):** if `hotfix_bypass` is missing or not `true`, should a hotfix wait like any other release (what I assumed), or should the bot refuse to start? This has to be settled before acceptance.

I haven't changed `.release-bot.yaml`; `hotfix_bypass: true` is required by ADR-0006 R1 and can land with the code.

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
- **R2** (`orders`). The service stores idempotency keys for 24 hours, counted from the end of the processing of the
  order request, not from its arrival.
````

### File: docs/adr/0010-event-sourced-order-book.md

````markdown
---
status: Rejected
---

# Compute the order book from an event journal

## Context

The service keeps the current orders in PostgreSQL tables. The proposal, discussed at the design meeting on December 18,
2026, was to record every change of an order in an event journal and to compute the current book from it.

The screens would read projections, which are tables built from the journal. They have to be rebuilt from the journal
whenever their layout changes. In a trial, one rebuild took 5 hours. The exchange is closed for 40 minutes a night.

## Decision

We will write every change of an order to an event journal and compute the current book from it.

### Rules

#### Event journal

- **R1** (`orders`). The service writes every change of an order to an event journal.
- **R2** (`orders`). The service computes the current book from the event journal.
- **R3** (`orders`). The service keeps the event journal for `<retention period>`.

### Justification

The team declined the proposal because a projection rebuild does not fit into the nightly closure: the trial rebuild took
5 hours, and the closure lasts 40 minutes. The team does not forbid event sourcing. With a much faster rebuild, it would
look at the proposal again.

## Open points

- **O1.** How long must the event journal be kept: 2 years or 10? @data-lead decides. Affects R3.
````

### Message to the user

I made both changes:

- **ADR-0009 R2** now counts the 24 hours from the end of processing, not from arrival. I added the 3-hour batch case to its context. It stays `Proposed`.
- **ADR-0010** records event sourcing as `Rejected`. It binds nothing, forbids nothing, and states that a much faster rebuild would reopen the question. The retention period stays as an open point for @data-lead, which doesn't block merging a rejected record.

Your records don't show a status for declined proposals, so I used `Rejected`. I left out `date`, which is for acceptance; the meeting date is in the context.

**One gap to settle before ADR-0009 is accepted:** what should a repeated request get while the first one is still being processed? No answer is stored yet, so R1 doesn't cover it. With processing taking up to 3 hours, a client that reconnects could enter the same orders twice. The repeat could be refused as "still in progress", or held until the first answer is ready. Which do you want?
