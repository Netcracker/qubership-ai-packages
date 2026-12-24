## Request 1

### File: docs/adr/0009-e-reader-loans.md

````markdown
# Lend an e-reader for 14 days, one per reader, with no holds and no renewals

## Status

Accepted

### Date

2026-12-24

### Related ADRs

- [ADR-0004: Keep one queue of holds per title](0004-one-queue-per-title.md)
- [ADR-0006: Lend a book for 21 days](0006-loan-period.md)

## Context

The libraries lend e-readers as well as books. The earlier lending rules were written for copies of titles, and an
e-reader has no title and no queue. For that reason, ADR-0004 as a whole and the loan period and renewal rules
ADR-0006 R1, ADR-0006 R2, and ADR-0006 R3 do not apply to e-readers.

### Goals

- **G1**. Keep the e-readers circulating among readers and branches.

## Decision

We will lend e-readers under rules of their own: one device per reader for 14 days, with no holds and no renewals. We
will remind the reader before the loan ends, count late days, lock overdue devices, and stop lending broken ones.

### Terms

- **e-reader**: a device that the libraries lend and identify by an inventory number. It has no title, so it is not a
  copy of one.
- **overdue**: the state of an e-reader whose loan has ended and that is not back at a branch.

### Rules

#### Loan

- **R1** (`loans`). A loan of an e-reader ends 14 days after the e-reader is handed out.
- **R2** (`loans`). A loan of an e-reader is never renewed.
- **R3** (`loans`). A reader who has an e-reader on loan cannot borrow another e-reader.

#### Holds

- **R4** (`holds`). The page of an e-reader offers no hold.
- **R5** (`holds`). A request to place a hold on an e-reader gets HTTP 409.

#### End of the loan

- **R6** (`notices`). The service sends the reader a notice the day before the loan of an e-reader ends.
- **R7** (`loans`). An e-reader returned after its loan ended adds late days to the reader's account at the rate of
  ADR-0006 R4. Late days for e-readers and for books form one total, and ADR-0006 R5 applies to that total.
- **R8** (`loans`). The service locks an e-reader remotely when the e-reader is 5 days overdue.
- **R9** (`loans`). The service lifts the remote lock of an e-reader when the e-reader is back at a branch.

#### Broken devices

- **R10** (`loans`). An e-reader returned with a broken screen is not lent until a librarian returns it to lending.

### Justification

The short loan, the ban on renewals, and the ban on holds all serve G1 (R1, R2, R4, R5).

### Alternatives considered

- **A1. Treat each e-reader model as a title.** Rejected by R5: e-readers would join the queues of holds, and a queue
  for 12 devices would be months long (G1).
- **A2. Lend an e-reader for the same period as a book.** Rejected by R1: the loan period of ADR-0006 R1 would leave
  most branches without a device to lend (G1).
````

### Message to the user

I wrote `docs/adr/0009-e-reader-loans.md` with the status `Accepted`. It has no open points. ADR-0004, ADR-0006, and ADR-0007 stay as they are.

**Please check before you merge:**

- **On which date did @example-manager accept the decision?** Your notes give no date, so I used today's, 2026-12-24.
- **Do your existing records have an `Owner` or `Participants and approvers` heading?** I could not see their metadata, so I left both out, and the record does not name @example-manager. If they do, @example-manager goes there as the approver. Who should be the owner?
- **Is the code for the e-reader page in `src/holds/`, and the code for the remote lock in `src/loans/`?** I assumed so when I tagged ADR-0009 R4, ADR-0009 R8, and ADR-0009 R9.

**How I handled the earlier records:**

- **Rules that do not apply:** this is a statement in Context, not a rule. The earlier rules are about copies of titles, and the record defines an e-reader as having no title, so nothing in ADR-0004 or ADR-0006 needs replacing.
- **Late days:** ADR-0006 R4 speaks only of a copy, so ADR-0009 R7 extends late days to e-readers. It uses the same rate and puts both kinds in one total for the limit in ADR-0006 R5.
- **Notices:** ADR-0009 R6 states only when the notice is sent. ADR-0007 already covers how every notice is sent, so I did not repeat or cite it.

The record has no Confirmation section because no checks exist for these rules yet. You can add them to the accepted record as the tests land.

## Request 2

### File: docs/adr/0009-last-known-copies.md

````markdown
# Show the last known number of copies when the catalog service fails

## Status

Accepted

### Date

2026-12-24

## Context

The lending page shows the number of copies, which depends on the catalog service. The numbers come from an export, and
its file format is described in sections 2 to 4 of the [catalog export description](https://example.org/catalog-export).

## Decision

We will show the last known number of copies, with the time it was read, when the catalog service fails or is too slow.
We will keep that number for a limited time that a setting controls.

### Terms

- **last known number**: the number of copies from the most recent successful read.
- **stops the start**: the process exits before it serves a request.

### Rules

#### Lending page

- **R1** (`loans`). When the catalog service answers with a status from 500 to 599, or does not answer within 2 seconds,
  the lending page shows the last known number and the time it was read, for as long as R2 keeps that number.

#### Age of the number

- **R2** (`loans`). The last known number is kept for the number of hours in `CATALOG_STALE_HOURS`, counted from the
  time it was read, and is not shown after that. The default of `CATALOG_STALE_HOURS` is 6.
- **R3** (`loans`). A value of `CATALOG_STALE_HOURS` outside the range from 1 to 24 stops the start.
````

### Message to the user

I wrote `docs/adr/0009-last-known-copies.md` with the status `Accepted`. The link to sections 2 to 4 of the export description is in Context.

**Please answer before you merge, because an accepted record is final after that:**

- **What should the lending page show when the catalog service fails and there is no number to show?** This happens when nothing has been read yet, or when the last number is older than `CATALOG_STALE_HOURS`. Your notes do not cover it, so no rule does, and the choice is left to whoever writes the code. If you want to settle it, for example with "number unavailable", I will add a rule.
- **Do the hours count from the time the number was read?** I assumed so in ADR-0009 R2.
- **On which date did @example-manager accept the decision?** Your notes give no date, so I used today's, 2026-12-24.
- **Do your existing records have an `Owner` or `Participants and approvers` heading?** I could not see their metadata, so I left both out, and the record does not name @example-manager. If they do, @example-manager goes there as the approver. Who should be the owner?
- **Is the code for the lending page and its setting in `src/loans/`?** I tagged all three rules `loans` on that assumption. If the code is elsewhere, the tags change, and the reading guide may need a new layer.

The notes give no reasons for the 2 seconds, the range, or the default, and mention no other options, so the record has no Justification or Alternatives considered. If the team weighed any, send them to me and I will add them. There is also no Confirmation section, because no checks exist yet. You can add them to the accepted record as the tests land.
