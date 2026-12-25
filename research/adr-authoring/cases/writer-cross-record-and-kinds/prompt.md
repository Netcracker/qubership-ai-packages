# Task

The user sends two requests, each in a repository of its own and with its own notes. Handle each request on its own, as
if the other did not exist.

For each request, give a heading `## Request 1` or `## Request 2`. Under it, give every file you would create or change
as a heading `### File: <path>`, followed by the file's full content in a fence of four backticks, and then a heading
`### Message to the user` with what you would tell the user. Ask nothing and wait for nothing: where you would ask the
user something, write the question in that message.

## Repository facts of Request 1

- Repository: example/release-bot, a Go service that publishes the releases of the company's libraries. A client asks it
  to publish a tag with `POST /publish`.
- `docs/adr/` holds the records 0001 to 0004 and a `README.md`, the reading guide. All four records are `Accepted` and
  merged on the main branch, which this branch starts from. The next free number is 0005. The records 0001 to 0003 are
  about the language of the release notes, the names of tags, and the signature of an archive.
- `release-policy.yaml` and `.release-bot.yaml` are configuration files at the root of the repository. The bot reads
  both.
- Today the bot answers `POST /publish` with HTTP 409 while a tag may not be published yet. No record decides that
  answer. No code for security hotfixes exists yet, and the repository has no test of `POST /publish`.
- `docs/adr/README.md` reads, in full:

````markdown
# Architecture decision records

## Layers

- `policy`: `release-policy.yaml` and `.release-bot.yaml`
- `publish`: `internal/publish/`
- `api`: `internal/api/`

`docs/adr/` and `.github/` belong to no layer.

## Which records bind a change

`Proposed` and `Accepted` records bind a change. `Rejected` and `Superseded` records do not.

## Writing code under the records

Read **Terms**, **Rules**, **Confirmation**, and **Implementation notes** of the records that govern the code. What no
rule states is your choice.

Cite a rule by its record and its number on one line, such as `ADR-0002 R1`, and several rules each with its own
record, such as `ADR-0002 R1, ADR-0002 R2`. Cite a rule of another repository as `example/tag-signer ADR-0003 R1`.

End commit messages and PR descriptions with the two trailers, `Implements` and `Defers`.

## Checking a change

Follow "Checking a change" in `.agents/skills/adr-authoring/SKILL.md`.
````

- `docs/adr/0004-release-cooldown.md` reads, in full:

````markdown
# Let a tag rest for 48 hours before it is published

## Status

Accepted

### Date

2026-04-13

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

- example/org-release-standards is another repository, which the release managers own. This branch cannot change it. Its
  `docs/adr/0005-quiet-weekends.md` reads, in full:

````markdown
# Keep weekends free of releases

## Status

Accepted

### Date

2026-02-02

## Context

Few people are on duty from Saturday to Sunday, and a broken release stays broken until Monday.

## Decision

We will publish releases on working days, and say so in every calendar the company keeps.

### Rules

#### Calendar

- **R1** (`calendar`). The release calendar marks every Saturday and Sunday as closed.
- **R2** (`calendar`). The release calendar is in UTC.

#### Automation

- **R3** (`automation`). No automation publishes a release on a Saturday or a Sunday.
````

## Notes of Request 1

"Please write down what we decided about security hotfixes."

- A release whose pull request has the label `security-hotfix` is published at once. It does not wait for the 48 hours
  of ADR-0004 R1, and the weekend ban of example/org-release-standards ADR-0005 R3 does not hold it up either. We know
  that this goes against both, and we want it that way.
- Reason: in November a fix for a leaked signing key was ready on a Friday evening and went out on Monday. The attack
  started on Saturday.
- `.release-bot.yaml` in this repository has to say `hotfix_bypass: true`.
- For such a release, `POST /publish` answers HTTP 202 where the clients get HTTP 409 now. Four teams have scripts that
  wait and ask again when they see 409.
- ADR-0004 is where everybody looks up the normal cooldown. The normal cooldown should go on having a record of its own,
  one that is about nothing else. It stays at 48 hours.
- We talked about a shorter cooldown of 4 hours for hotfixes. The attack in November took less than that.

## Repository facts of Request 2

- Repository: example/order-book, a Go service that keeps the buy and sell orders of an energy exchange.
- `docs/adr/` holds the records 0001 to 0009 and nothing else. All of them are merged on the main branch, which this
  branch starts from. The next free number is 0010. The records other than the three below decide nothing that the notes
  are about.
- The service keeps the current orders in PostgreSQL tables. No record decides that.
- `docs/adr/0003-match-by-price-and-time.md` reads, in full:

````markdown
---
status: Approved
date: 2026-01-15
---

# Match orders by price and then by time

## Context

Traders have to be able to tell which of two orders with one price is served first.

## Decision

We will match the best price first, and the older order first where two prices are equal.

### Rules

#### Matching

- **R1** (`matching`). An order is matched with the best price in the book.
- **R2** (`matching`). Of two orders with one price, the one accepted earlier is matched first.
````

- `docs/adr/0006-send-trades-by-mail.md` reads, in full:

````markdown
---
status: Deprecated
date: 2026-02-19
---

# Send each trade to the trader by mail

## Related ADRs

- [ADR-0007: Send each trade over the connection](0007-send-trades-over-the-connection.md): replaced whole by it

## Context

A trader has to learn of a trade.

## Decision

We will send a mail for each trade.

### Rules

#### Mail

- **R1** (`notify`). Each trade is sent to both traders by mail.
````

- `docs/adr/0009-idempotency-window.md` reads, in full:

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
- **R2** (`orders`). The service stores idempotency keys for 24 hours.
````

## Notes of Request 2

"Two things from the design meeting on December 18, for the records on this branch."

- ADR-0009 R2 does not say when the 24 hours start, and two of us read it differently. They count from the end of the
  processing of the request, not from its arrival. A request with a large batch of orders can take 3 hours to process.
- Event sourcing for the order book: proposed, discussed, and declined. We want that on record, so that we do not go
  through it again every spring. The proposal was to write every change of an order to an event journal and to compute
  the current book from it.
  - Why we declined: the tables that the screens read, the projections, have to be rebuilt from the journal whenever
    their layout changes. In the trial, one rebuild took 5 hours, and the exchange is closed for 40 minutes a night.
  - Nobody wants to forbid it for good. With a much faster rebuild we would look at it again.
  - How long the journal would have to be kept never got an answer: 2 years or 10. That was for @data-lead to say.
