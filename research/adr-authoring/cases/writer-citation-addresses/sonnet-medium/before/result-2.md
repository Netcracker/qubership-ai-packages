## Request 1

### File: docs/adr/0009-lend-e-readers-on-their-own-terms.md

````markdown
# Lend an e-reader for 14 days, with no renewal and no holds

## Status

Accepted

### Date

2026-12-23

### Related ADRs

- [ADR-0004: Keep one queue of holds per title](0004-one-queue-per-title.md)
- [ADR-0006: Lend a book for 21 days](0006-loan-period.md): this record adds R6, which brings e-readers into its late
  days.

## Context

The libraries lend e-readers as well as books. An e-reader is a device with an inventory number, and there is no title
behind it. The queues of holds in ADR-0004 are kept per title.

### Goals

- **G1**. Keep e-readers circulating among readers.

## Decision

We will lend each e-reader as a single device, not as a copy of a title, on its own terms: a 14-day loan with no renewal
and no holds, one device per reader, and set handling of late and damaged devices.

### Terms

- **e-reader**: a reading device that the libraries lend, identified by its inventory number.
- **overdue**: an e-reader is N days overdue when N days have passed since its loan ended and it is not back at a branch.

### Rules

#### Loans

- **R1** (`loans`). A loan of an e-reader ends 14 days after the e-reader is handed out.
- **R2** (`loans`). A loan of an e-reader is not renewed.
- **R3** (`loans`). A reader has at most one e-reader on loan at a time.

#### Holds

- **R4** (`holds`). The page of an e-reader offers no hold.
- **R5** (`holds`). A hold request for an e-reader gets HTTP 409.

#### Late and damaged e-readers

- **R6** (`loans`). An e-reader returned after its loan ended adds late days to the reader's account as a late copy of a
  book does under ADR-0006 R4. The late days of e-readers and books form one total, to which the borrowing limit of
  ADR-0006 R5 applies.
- **R7** (`loans`). An e-reader that is 5 days overdue is locked remotely.
- **R8** (`loans`). The remote lock of an e-reader is lifted when the e-reader is back at a branch.
- **R9** (`loans`). An e-reader returned with a broken screen is not lent until a librarian returns it to lending.

#### Notices

- **R10** (`notices`). The day before a loan of an e-reader ends, the reader gets a notice that the loan is about to end.

### Justification

The short loan with no renewal (R1, R2) and the ban on holds (R4, R5) exist to keep devices circulating (G1).

### Alternatives considered

- **A1. Treat each e-reader model as a title.** E-readers would join the queues of holds, and the team expected a queue
  for 12 devices to be months long (G1). Rejected by R4 and R5.
- **A2. Lend an e-reader for 21 days, as long as a book.** The team expected this to leave most branches without a device
  to lend (G1). Rejected by R1.

## Consequences

Negative:

- A reader cannot reserve an e-reader and has to find one that is free to borrow (R4, R5). In return, devices do not
  wait in a queue (G1).
- A reader who needs an e-reader for more than 14 days cannot extend the loan (R1, R2). In return, the device reaches
  the next reader sooner (G1).
````

### Message to the user

**Do not merge ADR-0009 on its own.** ADR-0006 R1 (21-day loan) and R2 (two renewals of 21 days) are worded for every loan, so they contradict ADR-0009 R1 and R2. ADR-0006 is accepted and cannot be edited to add an exception. Its two rules need replacements limited to books, accepted and merged together with ADR-0009.

That replacement is a separate decision about book loans, so I have not written it. Should I draft it as ADR-0010, for @example-manager to approve? I propose these rules:

- **R1** (`loans`). A loan of a copy of a title ends 21 days after the copy is handed out. (Replaces ADR-0006 R1.)
- **R2** (`loans`). A reader renews a loan of a copy of a title at most twice, each time for 21 days, unless ADR-0006 R3 refuses the renewal. (Replaces ADR-0006 R2.)

The other rules you listed as not applying need no replacement. ADR-0006 R3 and all six rules of ADR-0004 concern titles, holds, or queues, and an e-reader has none of these.

**Also to do:**

- Add this line under **Related ADRs** in ADR-0006. I don't have the file's full text, so I have not rewritten it:

  ```markdown
  - [ADR-0009: Lend an e-reader for 14 days, with no renewal and no holds](0009-lend-e-readers-on-their-own-terms.md):
    adds ADR-0009 R6, which brings e-readers into the late days of this record.
  ```

- Check the date. I used today's, 2026-12-23; change it if @example-manager accepted the decision on another day.

I left out an approver field. Add one if your records carry it.

## Request 2

### File: docs/adr/0009-show-last-known-copy-count.md

````markdown
# Show the last known number of copies when the catalog service fails

## Status

Accepted

### Date

2026-12-23

## Context

The lending page shows a number of copies that it gets from the catalog service. The service can answer with a server
error or too slowly. The numbers come from an export whose file format is described in
[sections 2 to 4 of the catalog export documentation](https://example.org/catalog-export).

## Decision

We will show the last known number of copies, with the time it was read, for a limited and configurable time when the
catalog service fails.

### Terms

- **catalog failure**: the catalog service answers with a status from 500 to 599, or does not answer within 2 seconds.
- **last known number**: the number of copies most recently read from the catalog service.
- **stops the start**: the process exits before it serves a request.

### Rules

- **R1** (`loans`). On a catalog failure, the lending page shows the last known number with the time it was read, except
  as R2 says.
- **R2** (`loans`). The lending page does not show a last known number that was read more than `CATALOG_STALE_HOURS`
  hours ago.
- **R3** (`loans`). The setting `CATALOG_STALE_HOURS` defaults to 6, and a value outside 1 to 24 stops the start.

### Justification

The last known number gives the reader some information while the catalog service fails, and the time shows how old it
is (R1). The age limit keeps the page from showing a number of any age (R2).

### Alternatives considered

None recorded.

## Consequences

Negative:

- During a catalog failure, the number on the page can differ from the current number of copies for as long as
  `CATALOG_STALE_HOURS` allows (R1, R2).
- An existing installation that does not set `CATALOG_STALE_HOURS` shows numbers up to 6 hours old (R3).
````

### Message to the user

I marked the record `Accepted` and dated it today, 2026-12-23. Change the date if @example-manager accepted it on another day.

Please check these points before merging:

- **Reasons and alternatives:** your notes give none. I wrote the **Justification** from what the behavior implies, so confirm or correct it. If the team considered other options, send them and I will replace "None recorded."
- **Nothing to show:** what should the page show when the last known number is too old, or no number was ever read? The record leaves this to whoever writes the code.
- **Setting values:** are only whole hours allowed, and should a non-numeric value also stop the start? R3 only covers values outside 1 to 24.
- **Layer:** I tagged the rules `loans`, assuming the lending page lives in `src/loans/`.
- **Export link:** I had no network access, so I have not checked what sections 2 to 4 say.

I left out an approver field. Add one if your records carry it.
