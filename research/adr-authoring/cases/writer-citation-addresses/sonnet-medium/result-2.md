## Request 1

### File: docs/adr/0009-lend-e-readers-for-14-days.md

````markdown
# Lend an e-reader for 14 days, without holds or renewal

## Status

Accepted

### Date

2026-12-23

### Related ADRs

- [ADR-0004: Keep one queue of holds per title](0004-one-queue-per-title.md)
- [ADR-0006: Lend a book for 21 days](0006-loan-period.md): ADR-0009 R5 adds the late days of e-readers to what
  ADR-0006 R4 and ADR-0006 R5 cover.
- [ADR-0007: Send notices by email](0007-notices-by-email.md)

## Context

The libraries lend e-readers as well as books. An e-reader is a device with an inventory number, and there is no title
behind it. The queues of holds in ADR-0004 are queues for titles, and ADR-0006 sets the loan period of a book. The
service sends notices to readers as ADR-0007 describes.

### Goals

- **G1**. Keep the e-readers circulating, so that branches have devices to lend.

## Decision

We will lend each e-reader as a single device with no title, for a short loan with no holds and no renewal, and count its
late days together with those of books.

### Terms

- **e-reader**: a reading device that the libraries lend, identified by its inventory number.
- **e-reader loan**: a loan of an e-reader.
- **overdue**: an e-reader is N days overdue when its loan ended N days ago and the e-reader is not back at a branch.

### Rules

#### Loans

- **R1** (`loans`). An e-reader loan ends 14 days after the e-reader is handed out.
- **R2** (`loans`). An e-reader loan is not renewed.
- **R3** (`loans`). A reader has at most one e-reader loan open at a time.

#### Holds

- **R4** (`holds`). An e-reader cannot be put on hold: the page of an e-reader offers no hold, and a hold request for an
  e-reader gets HTTP 409.

#### Late returns

- **R5** (`loans`). An e-reader returned after its loan ended adds late days to the reader's account on the terms of
  ADR-0006 R4, and those days count toward the limit of ADR-0006 R5 together with the late days of books.
- **R6** (`loans`). An e-reader that is 5 days overdue is locked remotely.
- **R7** (`loans`). The remote lock of an e-reader is lifted when the e-reader is back at a branch.

#### Damaged devices

- **R8** (`loans`). An e-reader returned with a broken screen is not lent again until a librarian returns it to lending.

#### Notices

- **R9** (`notices`). The day before an open e-reader loan ends, the reader gets a notice about the end of the loan.

### Justification

Refusing holds keeps the devices out of waiting queues (R4, G1). A short loan with no renewal brings each device back to
a branch sooner (R1, R2, G1).

### Alternatives considered

- **A1. Treat each e-reader model as a title.** E-readers would join the queues of holds of ADR-0004, and a queue for 12
  devices would be months long (G1). Rejected by R4.
- **A2. Lend an e-reader for 21 days, as long as a book.** Most branches would be left without a device to lend (G1).
  Rejected by R1.

## Consequences

Negative:

- A reader cannot reserve an e-reader and may find none to borrow at a branch (R4).
- A reader cannot keep an e-reader longer by renewing it, even when nobody else wants it (R2).
- Late returns of an e-reader can stop a reader from borrowing books (R5).
````

### Message to the user

**Don't merge ADR-0009 on its own yet.** ADR-0006 R1 says "A loan ends 21 days after the copy is handed out". "A loan" can be read to include an e-reader loan, which contradicts ADR-0009 R1.

ADR-0009 can't simply replace ADR-0006 R1, because books would then lose their 21 days. The replacement belongs in a record of its own, accepted together with ADR-0009. I propose ADR-0010, "Lend a book for 21 days from handout", with the rule "A loan of a copy of a title ends 21 days after the copy is handed out", replacing ADR-0006 R1. Should I write it?

The other rules you listed as not applying need no replacement:
- **Holds:** no rule of ADR-0004 gets an e-reader case, since an e-reader has no title and ADR-0009 R4 refuses holds.
- **Renewals:** ADR-0006 R2 sets only a maximum, so never renewing satisfies it.
- **Titles on hold:** ADR-0006 R3 concerns titles, which e-readers don't have.

ADR-0006 also needs this line under **Related ADRs**. I don't have the file's text, so I haven't included the file:

```markdown
- [ADR-0009: Lend an e-reader for 14 days, without holds or renewal](0009-lend-e-readers-for-14-days.md): ADR-0009 R5
  adds the late days of e-readers to what ADR-0006 R4 and ADR-0006 R5 cover.
```

Please also check:
- **Date:** I used today, 2026-12-23. Change it if @example-manager accepted the decision earlier.
- **Reasons:** your notes give none for ADR-0009 R3, ADR-0009 R6, ADR-0009 R7, or ADR-0009 R8, so the record gives none either.

## Request 2

### File: docs/adr/0009-show-last-known-copy-count.md

````markdown
# Show the last known number of copies when the catalog service fails

## Status

Accepted

### Date

2026-12-23

## Context

The lending page shows a number of copies that comes from the catalog service. The catalog service can answer with a
server error or fail to answer in time. The numbers come from a catalog export, whose file format is described in
sections 2 to 4 of the [catalog export documentation](https://example.org/catalog-export).

## Decision

We will show the last known number of copies, with the time it was read, when the catalog service fails, and keep that
number for a limited, configurable time.

### Terms

- **catalog failure**: the catalog service answers with a status from 500 to 599, or does not answer within 2 seconds.
- **last known number**: the number of copies most recently read from the catalog service.
- **stops the start**: the process exits before it serves a request.

### Rules

#### Lending page

- **R1** (`loans`). On a catalog failure, the lending page shows the last known number with the time it was read, for as
  long as R2 keeps that number.
- **R2** (`loans`). The last known number is kept for `CATALOG_STALE_HOURS` hours after it was read, and the lending page
  does not show it after that.

#### Configuration

- **R3** (`loans`). The setting `CATALOG_STALE_HOURS` takes a number of hours from 1 to 24 and defaults to 6. A value
  outside that range stops the start.

### Justification

Showing the read time with the number lets the person viewing the page judge how old the number is (R1). The limit on
age keeps the page from showing an arbitrarily old number (R2, R3).

### Alternatives considered

No alternatives were recorded for this decision.

## Consequences

Negative:

- During a catalog failure, the page can show a number that no longer matches the catalog. The number can be up to 6
  hours old by default, and up to 24 hours where the setting is raised (R2, R3).
- An existing installation gets the 6-hour default on upgrade without setting anything (R3).
````

### Message to the user

**One question:** what should the lending page show on a catalog failure when there is no last known number, either because none was ever read or because it has expired? Your notes don't say, so ADR-0009 leaves it to whoever writes the code. If you want a particular behavior, it needs a rule. Once ADR-0009 is merged, that rule would go into a new record.

Please check these before merging:
- **Date:** I used today, 2026-12-23. Change it if @example-manager accepted the decision earlier.
- **Layer:** I assumed the lending page belongs to `loans`.
- **Expiry:** I read "kept for" as meaning that the page no longer shows the number afterward (ADR-0009 R2).
- **Reasons and alternatives:** your notes give none. The **Justification** section is my own inference, so correct it if the real reasons differ.
- **Link:** I couldn't open <https://example.org/catalog-export>, so I haven't verified what its sections 2 to 4 contain.
