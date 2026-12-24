## Request 1

### File: docs/adr/0009-e-reader-lending.md

````markdown
# Lend an e-reader for 14 days, without renewals or holds

## Status

Proposed

### Related ADRs

- [ADR-0006: Lend a book for 21 days](0006-loan-period.md): replaces its R1, the end of a loan, and its R2, renewals.
  R1 and R2 of this record decide these cases for e-reader loans. Adds to its R4, late days, the case of an e-reader
  (R6 of this record).

## Context

The libraries lend e-readers as well as books. An e-reader is a device with an inventory number, and there is no title
behind it. The libraries have few devices of a model to share among their readers.

### Goals

- **G1**. Keep e-readers circulating.

## Decision

We will lend each e-reader as a single device for 14 days, without renewals or holds, with its own handling of late
returns, damage, and notices.

### Terms

- **e-reader**: a reading device that the libraries lend, identified by its inventory number.
- **e-reader loan**: a loan of one e-reader to one reader.
- **days overdue**: the number of days since an e-reader loan ended while the e-reader is not back at a branch.

### Rules

#### Loans

- **R1** (`loans`). An e-reader loan ends 14 days after the e-reader is handed out.
- **R2** (`loans`). An e-reader loan is never renewed.
- **R3** (`loans`). A reader who has an e-reader on loan is refused a loan of another e-reader.

#### Holds

- **R4** (`holds`). The page of an e-reader offers no hold.
- **R5** (`holds`). A hold request for an e-reader gets HTTP 409.

#### Late and damaged e-readers

- **R6** (`loans`). An e-reader returned after its loan ended adds late days to the reader's account, counted as
  ADR-0006 R4 counts them for a copy. The limit of ADR-0006 R5 counts these late days together with those from books.
- **R7** (`loans`). An e-reader that is 5 days overdue is locked remotely.
- **R8** (`loans`). The remote lock of an e-reader is lifted when the e-reader is back at a branch.
- **R9** (`loans`). An e-reader returned with a broken screen is not lent again until a librarian returns it to lending.

#### Notices

- **R10** (`notices`). The day before an e-reader loan ends, the reader gets a notice.

### Justification

The ban on holds keeps e-readers out of long queues (R4, R5, G1). The short loan with no renewal brings each device back
sooner for the next reader (R1, R2, G1).

### Alternatives considered

- **A1. Treat each e-reader model as a title.** E-readers would join the queues of holds, and the team expected a queue
  for 12 devices to be months long (G1). Rejected by R5.
- **A2. Lend an e-reader for 21 days, as long as a book.** The team expected this to leave most branches without a device
  to lend (G1). Rejected by R1.

## Consequences

Negative:

- A reader cannot reserve an e-reader, so there may be none to borrow when the reader visits a branch (R4, R5). In
  return, no queue builds up for the devices (G1).
- A reader who needs an e-reader for more than 14 days cannot renew the loan (R2). In return, the device is free for
  another reader sooner (G1).

Follow-ups:

- When this record is accepted, ADR-0006 gains a line under **Related ADRs** that names what this record replaces and
  adds.
- R1 and R2 of ADR-0006 need replacements for loans of books, in a record of their own that is accepted together with
  this one.
````

### Message to the user

**I left ADR-0009 as `Proposed`, although the lending manager has accepted the decision.** R1 and R2 of ADR-0006 (21 days, two renewals) cover every loan, so they clash with the e-reader rules. An accepted rule can only be replaced whole, so books also need replacement rules. Those don't belong in a record about e-readers.

**Should I write that second record?** I propose `docs/adr/0010-book-loan-period.md`, "Lend a book for 21 days, with at most two renewals":

- **R1** (`loans`): A loan of a book ends 21 days after the copy is handed out.
- **R2** (`loans`): A reader renews a loan of a book at most twice, each time for 21 days.

Accept both records together: set each to `Accepted`, add the date, and add the line in ADR-0006. If ADR-0009 were accepted alone, it would leave books without a loan period or renewal rule.

What I did not replace:

- **ADR-0006 R3** (no renewal while a hold is open): it never requires a renewal, so it doesn't clash with "never renewed".
- **The six holds rules (ADR-0004):** none can apply to an e-reader, which has no title and cannot be held. They need no exception.
- **ADR-0006 R4 and R5:** they stay in force. R6 of the new record says that late e-readers count too, because R4 speaks only of a "copy".

## Request 2

### File: docs/adr/0009-stale-copy-count.md

````markdown
# Show the last known number of copies when the catalog service fails

## Status

Accepted

### Date

2026-12-23

## Context

The lending page shows a number of copies, which depends on the catalog service. The service can answer with a server
error or be too slow to answer. The numbers come from an export whose file format is described in sections 2 to 4 of the
[catalog export description](https://example.org/catalog-export).

## Decision

We will show the last known number of copies on the lending page, with the time it was read, when the catalog service
fails.

### Rules

- **R1** (`loans`). When the catalog service answers with a status from 500 to 599, or does not answer within 2 seconds,
  the lending page shows the last known number of copies with the time it was read, if that number is still kept (R2).
- **R2** (`loans`). The last known number of copies is kept for `CATALOG_STALE_HOURS` hours after it was read. The
  default of `CATALOG_STALE_HOURS` is 6.
- **R3** (`loans`). A `CATALOG_STALE_HOURS` value outside the range 1 to 24 stops the start.

### Justification

The sources record no reason for this choice.

### Alternatives considered

The sources record no alternatives.

## Consequences

Negative:

- During a catalog failure, the lending page can show a number that is out of date by up to `CATALOG_STALE_HOURS` hours
  (R1, R2). The time shown with the number lets the reader see how old it is.
````

### Message to the user

I wrote this record as `Accepted`. Please check or answer these:

- **Date:** I used today, 2026-12-23. If the lending manager accepted it on another day, change the date before merging.
- **No kept number:** what should the page show if the catalog fails and no number is kept, either because it expired or because none was ever read? The notes don't say, so the record leaves that to the implementer. If you want a specific behavior, it needs a rule, added before the record merges.
- **Reason and alternatives:** why show an old number rather than, for example, no number or an error? Did the team consider other options? Your notes give neither, so both sections say that none is recorded. It's best to fill them in before merging.
- **Layer:** I tagged all three rules `loans`, assuming the lending page lives in `src/loans/`.
- **Export link:** I couldn't open it, so the record only points to sections 2 to 4, as your notes describe them.
