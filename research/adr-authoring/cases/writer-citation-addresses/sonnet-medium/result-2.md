## Request 1

### File: docs/adr/0009-lend-e-readers-for-14-days.md

````markdown
# Lend e-readers for 14 days, with no holds and no renewal

## Status

Proposed

## Related ADRs

- [ADR-0004: Keep one queue of holds per title](0004-one-queue-per-title.md): this record adds ADR-0009 R4 and
  ADR-0009 R5.
- [ADR-0006: Lend a book for 21 days](0006-loan-period.md): this record adds ADR-0009 R1, ADR-0009 R2, ADR-0009 R3,
  and ADR-0009 R6.
- [ADR-0007: Send notices by email](0007-notices-by-email.md): this record adds ADR-0009 R10.

## Context

The libraries lend e-readers as well as books. An e-reader is a device with an inventory number, and there is no title
behind it. The queues of holds of ADR-0004 are kept by title, so an e-reader belongs to none of them. The loan period
and late days of ADR-0006 were decided for the lending of books.

### Goals

- **G1**. Keep e-readers circulating, so that branches have devices to lend.

## Decision

We will lend e-readers on terms of their own: a 14-day loan with no holds and no renewal, with limits for readers and
handling for overdue and damaged devices.

### Terms

- **e-reader**: a reading device that the libraries lend, identified by its inventory number.

### Rules

#### Loans

- **R1** (`loans`). A loan of an e-reader ends 14 days after the e-reader is handed out.
- **R2** (`loans`). A loan of an e-reader is not renewed.
- **R3** (`loans`). A reader has at most one e-reader on loan at a time.

#### Holds

- **R4** (`holds`). A request to place a hold on an e-reader gets HTTP 409.
- **R5** (`holds`). The page of an e-reader offers no hold.

#### Overdue and damaged e-readers

- **R6** (`loans`). An e-reader returned after its loan ended adds late days to the reader's account as ADR-0006 R4
  counts them for a copy, and those days count toward the limit of ADR-0006 R5 together with the late days from books.
- **R7** (`loans`). An e-reader that is not returned is locked remotely when it is 5 days past the end of its loan.
- **R8** (`loans`). The remote lock of an e-reader is lifted when the e-reader is back at a branch.
- **R9** (`loans`). An e-reader returned with a broken screen is not lent again until a librarian returns it to lending.

#### Notices

- **R10** (`notices`). The day before the loan of an e-reader ends, a notice about it is issued to the reader.

### Justification

A ban on holds (R4, R5) and a short loan with no renewal (R1, R2) keep devices circulating (G1). The notice of R10 is
sent by email as ADR-0007 describes, like the other notices.

### Alternatives considered

- **A1. Treat each e-reader model as a title, with a queue of holds.** E-readers would join the queues of ADR-0004, and
  the team expected a queue for 12 devices to be months long (G1). Rejected by R4.
- **A2. Lend e-readers for 21 days, as books are lent.** The team expected this to leave most branches without a device
  to lend (G1). Rejected by R1.

## Consequences

Negative:

- A reader cannot reserve an e-reader (R4, R5) or keep one longer by renewing (R2). Both costs buy circulation (G1).

Follow-ups:

- Once this record is accepted, add a line under **Related ADRs** in ADR-0004 and ADR-0006 that names what this record
  adds.

## Open points

- **O1.** ADR-0006 R1 sets a different loan period and is not limited to books, so it contradicts R1 for e-readers. The
  proposed answer is a separate record that replaces ADR-0006 R1 with a rule for loans of books, accepted together with
  this record. The lending manager, @example-manager, decides. Affects R1.
````

### Message to the user

I set ADR-0009 to `Proposed`, although you said the decision is accepted, because one conflict is still open. ADR-0006 R1 gives every loan 21 days, and ADR-0009 R1 gives an e-reader loan 14. An accepted record can't be edited, so ADR-0006 R1 has to be replaced by a rule that covers books only. That rule is about books, so it belongs in its own record.

**May I write it as ADR-0010?** It would be titled "Lend a book for 21 days from the day it is handed out", with this rule: "A loan of a book ends 21 days after the copy is handed out." It would replace ADR-0006 R1. If @example-manager accepts it, both records can become `Accepted` together.

How I handled the rules you said don't apply:

- **Holds (ADR-0004):** its rules already don't reach e-readers, which have no title or queue. Listing them as replaced would switch them off for books too.
- **ADR-0006 R2 and ADR-0006 R3:** neither needs replacing. Never renewing stays within the limit in ADR-0006 R2, and ADR-0006 R3 concerns titles.
- **Late days:** ADR-0006 R4 speaks of a "copy", which may not include a device, so ADR-0009 R6 says explicitly that e-readers count.

I read "5 days overdue" in ADR-0009 R7 as 5 days past the end of the loan.

## Request 2

### File: docs/adr/0009-show-last-known-copy-count.md

````markdown
# Show the last known number of copies when the catalog service fails

## Status

Accepted

### Date

2026-12-23

## Context

The lending page shows a number of copies that comes from the catalog service. The service can answer with a server
error or take too long to answer. The numbers come from the catalog export, whose file format is described in
[sections 2 to 4 of the catalog export documentation](https://example.org/catalog-export).

## Decision

We will show the last known number of copies on the lending page, for a limited time, when the catalog service fails.

### Terms

- **catalog failure**: the catalog service answers with a status from 500 to 599, or does not answer within 2 seconds.
- **last known number**: the number of copies most recently read from the catalog service.
- **stops the start**: the process exits before it serves a request.

### Rules

#### Lending page

- **R1** (`loans`). On a catalog failure, the lending page shows the last known number with the time it was read, if no
  more than `CATALOG_STALE_HOURS` hours have passed since that time.

#### Setting

- **R2** (`loans`). The setting `CATALOG_STALE_HOURS` takes a whole number of hours from 1 to 24 and defaults to 6. Any
  other value stops the start.

### Justification

A reader still sees a number of copies during a catalog failure, and the time shows how old it is (R1). The limit keeps
the page from showing a number of any age (R1), and each installation can choose the limit within the range (R2).

## Consequences

Negative:

- During a catalog failure, the number on the page can be out of date by as much as `CATALOG_STALE_HOURS` hours (R1).
- An installation that does not set `CATALOG_STALE_HOURS` gets the default of R2 on upgrade.
````

### Message to the user

I marked ADR-0009 `Accepted` and dated it today, 2026-12-23. Change the date if @example-manager accepted it on another day.

Please check these points:

- **No usable number:** your notes don't say what the page shows when the last known number is too old, or when none was ever read. The record leaves that to whoever implements it. If you want it decided, tell me what the page should show. Since the record is accepted, after it merges that takes a new record.
- **"Kept for":** I read it as how long the number may be shown, not as a requirement to delete it afterward.
- **Whole hours:** ADR-0009 R2 assumes `CATALOG_STALE_HOURS` takes whole numbers only.
- **Layer:** I tagged both rules `loans`, assuming the lending page lives in `src/loans/`.
- **Reasons and alternatives:** your notes give neither. The **Justification** is my own reading of the decision, and I left out **Alternatives considered**. Send me any options the team rejected if you want them recorded.
