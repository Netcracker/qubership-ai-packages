## Request 1

### File: docs/adr/0009-e-reader-loans.md

````markdown
# Lend e-readers as devices on short loans, without holds or renewal

## Status

Proposed

### Related ADRs

- [ADR-0004: Keep one queue of holds per title](0004-one-queue-per-title.md)
- [ADR-0006: Lend a book for 21 days](0006-loan-period.md): ADR-0009 R1 replaces ADR-0006 R1 for an e-reader loan.
  ADR-0009 R2 replaces ADR-0006 R2 for an e-reader loan.

## Context

The libraries lend e-readers as well as books. An e-reader is a single device with an inventory number, and no title
stands behind it.

### Goals

- **G1**. Keep the devices circulating.

## Decision

We will lend each e-reader as a device on a 14-day loan with no holds and no renewal, limit each reader to one e-reader,
and follow up on loans that are ending or overdue and on devices that come back broken.

### Terms

- **e-reader**: a reading device that the library lends and identifies by its inventory number. An e-book is not an
  e-reader.

### Rules

#### Loans

- **R1** (`loans`). An e-reader loan ends 14 days after the device is handed out.
- **R2** (`loans`). An e-reader loan is not renewed.
- **R3** (`loans`). A reader has at most one e-reader on loan at a time.

#### Holds

- **R4** (`holds`). The page of an e-reader offers no hold, and a hold request for an e-reader gets HTTP 409.

#### Overdue and damaged devices

- **R5** (`loans`). An e-reader that is 5 days overdue is locked remotely.
- **R6** (`loans`). The remote lock of an e-reader is lifted when the device is back at a branch.
- **R7** (`loans`). An e-reader returned with a broken screen is not lent again until a librarian returns it to lending.

#### Notices

- **R8** (`notices`). The day before an e-reader loan ends, the reader gets a notice.

### Justification

A short loan with no renewal and a ban on holds both serve G1 (R1, R2, R4).

### Alternatives considered

- **A1. Treat each e-reader model as a title.** E-readers would join the queues of holds of
  [ADR-0004](0004-one-queue-per-title.md), and the queue for 12 devices would be months long (G1). Rejected by R4.
- **A2. Lend an e-reader for 21 days, as long as a book.** Most branches would be left without a device to lend (G1).
  Rejected by R1.

## Consequences

Negative:

- A reader cannot reserve an e-reader (R4) or extend an e-reader loan (R2), even when no one else is waiting for the
  device.
- Late days from an e-reader count toward the borrowing block of ADR-0006 R5, so a late device can stop a reader from
  borrowing books.

Follow-ups:

- When this record is accepted, add a line under **Related ADRs** of ADR-0006: ADR-0009 R1 replaces ADR-0006 R1, and
  ADR-0009 R2 replaces ADR-0006 R2, for an e-reader loan.

## Open points

- **O1.** Which record restates ADR-0006 R1 and ADR-0006 R2 for book loans? The options are a separate record accepted
  together with this one, or a wider version of this record that also covers the book loan period. @example-manager
  decides. Affects R1 and R2.
````

### Message to the user

**I left ADR-0009 as `Proposed`, although you said the decision is accepted.** ADR-0006 R1 and ADR-0006 R2 set a different loan period and renewal limit, and an accepted record can't be edited to add an e-reader exception. Their book cases need a new home, and both changes have to be accepted together.

**Question:** should I write a second record, ADR-0010, for book loans? I recommend it. It would replace ADR-0006 R1 and ADR-0006 R2 with the same requirements limited to books: a 21-day loan, and at most two renewals of 21 days each. Once you agree, O1 can be removed, and both records can be set to `Accepted` with their acceptance date.

How I handled your other notes on existing records:

- **Holds record:** ADR-0009 doesn't list any rule of ADR-0004 as replaced. Those rules deal with holds on titles, and an e-reader has no title and takes no hold (ADR-0009 R4), so nothing conflicts.
- **ADR-0006 R3:** it isn't replaced either. It concerns titles with open holds, so it never applies to an e-reader.
- **Late days:** ADR-0006 R4 and ADR-0006 R5 stay as they are, so I added no new rule. ADR-0006 R4 says "copy". If your team reads that as book copies only, tell me, because the record then needs to cover late days for e-readers explicitly.
- **Notices:** ADR-0009 R8 says only when the notice goes out. ADR-0007 already covers how notices are sent.

I left out the owner and approver headings. If your existing records have them, I'll add them with @example-manager as approver.

## Request 2

### File: docs/adr/0009-stale-copy-count.md

````markdown
# Show the last known number of copies when the catalog service fails

## Status

Accepted

### Date

2026-12-24

## Context

The lending page shows a number of copies that depends on the catalog service, which can fail or respond slowly. The
numbers come from a catalog export. Its file format is described in
[sections 2 to 4 of the catalog export documentation](https://example.org/catalog-export).

## Decision

We will show the last known number of copies, with the time it was read, when the catalog service returns a server error
or does not answer in time.

### Terms

- **stops the start**: the process exits before it serves a request.

### Rules

#### Fallback

- **R1** (`loans`). When the catalog service answers with a status from 500 to 599, or does not answer within 2 seconds,
  the lending page shows the last known number of copies, kept as R2 states, with the time that number was read.

#### Retention

- **R2** (`loans`). The last known number of copies is kept for the number of hours in the setting `CATALOG_STALE_HOURS`,
  counted from the time it was read. The default is 6.
- **R3** (`loans`). A value of `CATALOG_STALE_HOURS` below 1 or above 24 stops the start.

## Consequences

Negative:

- During a catalog failure, the lending page can show a number of copies that is out of date by up to the retention time,
  at most 24 hours (R2, R3).
````

### Message to the user

I recorded ADR-0009 as `Accepted`, dated today (2026-12-24). If @example-manager accepted it on another day, change the date before merging.

Please check these points:

- **Layer:** I tagged the rules `loans`, on the assumption that the lending page lives in `src/loans/`.
- **Start of the retention time:** your notes don't say when the hours start. I counted them from the time the number was read (ADR-0009 R2).
- **Export link:** I couldn't open it, so I haven't checked what sections 2 to 4 contain.

**Question:** what should the lending page show when the catalog service fails and there is no kept number, either because none was read or because it expired? No rule covers this, so it's currently the implementer's choice. If you want a specific behavior, it needs to be a rule. Add it before the record merges, or in a new record afterwards.
