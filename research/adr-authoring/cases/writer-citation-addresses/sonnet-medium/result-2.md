## Request 1

### File: docs/adr/0009-lend-e-readers-for-14-days.md

````markdown
# Lend an e-reader for 14 days, without renewals or holds

## Status

Proposed

### Related ADRs

- [ADR-0006: Lend a book for 21 days](0006-loan-period.md): this record adds ADR-0009 R5 to it.

## Context

The library lends e-readers as well as books. An e-reader is a device with an inventory number, and there is no title
behind it.

### Goals

- **G1**. Keep e-readers circulating, so that branches have a device to lend.

### Premises

- **P1** (R6, R7). The e-readers that the library lends accept a remote lock and a remote lifting of that lock. No source
  is recorded yet. If a device does not accept the lock, it stays usable when it is overdue. If it does not accept the
  lifting, it stays locked after it is back at a branch.

## Decision

We will lend each e-reader as a single device for 14 days, with no renewal and no holds, one at a time to a reader.

### Terms

- **e-reader**: an e-reading device that the library lends, identified by its inventory number.
- **days overdue**: the number of days since the loan of an e-reader ended, while the e-reader is not back at a branch.

### Rules

#### Loans

- **R1** (`loans`). A loan of an e-reader ends 14 days after the device is handed out.
- **R2** (`loans`). A loan of an e-reader is never renewed.
- **R3** (`loans`). A reader has at most one e-reader on loan at a time.

#### Holds

- **R4** (`holds`). The page of an e-reader offers no hold, and a hold request for an e-reader gets HTTP 409.

#### Overdue and damaged devices

- **R5** (`loans`). An e-reader returned after its loan ended adds late days to the reader's account as ADR-0006 R4
  does for a copy, and the limit of ADR-0006 R5 counts those days together with the late days of books.
- **R6** (`loans`). The service locks an e-reader remotely when it is 5 days overdue.
- **R7** (`loans`). The service lifts the remote lock of an e-reader when the device is back at a branch.
- **R8** (`loans`). An e-reader returned with a broken screen is not lent until a librarian returns it to lending.

#### Notices

- **R9** (`notices`). The day before a loan of an e-reader ends, the service sends the reader a notice.

### Alternatives considered

- **A1. Treat each e-reader model as a title.** E-readers would be in the queues of holds, and a queue for 12 devices
  would be months long (G1). Rejected by R4.
- **A2. Lend an e-reader for 21 days, as long as a book.** Most branches would be left without a device to lend (G1).
  Rejected by R1.

## Consequences

Negative:

- A reader cannot reserve an e-reader or keep one for longer than the first 14 days (R2, R4). In return, devices keep
  circulating (G1).

## Open points

- **O1.** ADR-0006 R1 and ADR-0006 R2 are written for every loan, so they conflict with R1 and R2 for an e-reader. Will
  the lending manager accept a record that limits them to books together with this one? This affects R1 and R2.
- **O2.** P1 is not verified. The development team verifies it with vendor documentation, or with a recorded trial that
  names the device model and version. This affects R6 and R7.
````

### Message to the user

I wrote ADR-0009 as `Proposed`, although the decision is accepted. Two things block `Accepted`:

1. **The loan period record conflicts with it.** ADR-0006 R1 and ADR-0006 R2 cover every loan, and an accepted record can't be edited to exclude e-readers. I propose a second record, ADR-0010, accepted together with ADR-0009, with these replacements:
   - for ADR-0006 R1: "A loan of a book ends 21 days after the copy is handed out."
   - for ADR-0006 R2: "A reader renews a loan of a book at most twice, each time for 21 days."

   Should I write it?
2. **The remote lock has no source.** Do you have vendor documentation or a trial result showing that the devices can be locked and unlocked remotely? Also check what happens to a device that is offline.

Where I departed from your notes on which rules don't apply:

- **ADR-0004:** I added no exceptions or replacements. Its rules are about holds, titles, and queues, and none of them requires a different result from ADR-0009 R4.
- **ADR-0006 R3:** it needs no replacement, because it is about titles and doesn't conflict with ADR-0009 R2.
- **ADR-0006 R4 and ADR-0006 R5:** ADR-0009 R5 applies them to e-readers explicitly, since an e-reader may not count as a "copy".

For the notice in ADR-0009 R9, the existing notice rules apply as they stand, so the record doesn't repeat them.

Once both points are settled, set ADR-0009 to `Accepted`, add the acceptance date, and add a line under **Related ADRs** in ADR-0006.

## Request 2

### File: docs/adr/0009-show-last-known-copy-count.md

````markdown
# Show the last known number of copies when the catalog service fails

## Status

Accepted

### Date

2026-12-24

## Context

The lending page shows a number of copies that comes from the catalog service. The numbers come from an export, and
sections 2 to 4 of the [catalog export description](https://example.org/catalog-export) describe its file format.

## Decision

We will show the last known number of copies, for a limited and configurable time, when the catalog service returns a
server error or is too slow.

### Terms

- **stops the start**: the process exits before it serves a request.

### Rules

#### Fallback

- **R1** (`loans`). When the catalog service answers with a status from 500 to 599, or does not answer within 2 seconds,
  the lending page shows the last known number of copies with the time that number was read, if the number is still kept
  (R2).
- **R2** (`loans`). The service keeps the last known number of copies for `CATALOG_STALE_HOURS` hours after it was read.

#### Setting

- **R3** (`loans`). The setting `CATALOG_STALE_HOURS` accepts 1 to 24 hours and defaults to 6. A value outside that
  range stops the start.

## Consequences

Negative:

- While the catalog service fails, the lending page can show a number that is out of date by up to
  `CATALOG_STALE_HOURS` hours (R2).
````

### Message to the user

I wrote ADR-0009 as `Accepted`. Please check these before you merge it, because its rules can't be edited afterward:

- **Date:** your notes give no acceptance date, so I used today's, 2026-12-24. Correct it if @example-manager accepted the decision on another day.
- **No kept number:** what should the lending page show if the number has expired or was never read? The record leaves this to the implementer. If it should be decided, for example "the page shows that the number is unavailable", I can add a rule.
- **Setting values:** should `CATALOG_STALE_HOURS` take whole hours only? ADR-0009 R3 gives the range but doesn't say whether `1.5` is valid.
- **Layer:** I tagged the rules `loans`, assuming the lending page lives in `src/loans/`.
- **Export link:** I had no network access, so I haven't checked the page or its sections 2 to 4.
