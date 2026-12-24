## Request 1

### File: docs/adr/0009-e-reader-loans.md

````markdown
# Lend an e-reader for 14 days, without renewals or holds

## Status

Accepted

### Date

2026-12-24

### Related ADRs

- [ADR-0004: Keep one queue of holds per title](0004-one-queue-per-title.md)
- [ADR-0006: Lend a book for 21 days](0006-loan-period.md)

## Context

The libraries lend e-readers as well as books. ADR-0004 and ADR-0006 set their queues and loan periods for titles and
the copies of titles. An e-reader has no title behind it, so its loans need rules of their own.

### Goals

- **G1**. Keep e-readers circulating, so that branches have a device to lend.

## Decision

We will lend e-readers one per reader, for 14 days, without renewals or holds. We will remind the reader before the loan
ends, count late days together with those of books, lock a device that stays overdue, and take a device with a broken
screen out of lending.

### Terms

- **e-reader**: a reading device that the libraries lend, identified by its inventory number. It has no title and is not
  a copy of one.

### Rules

#### Loans

- **R1** (`loans`). The loan of an e-reader ends 14 days after the device is handed out.
- **R2** (`loans`). A request to renew the loan of an e-reader is refused, and the end of the loan does not change.
- **R3** (`loans`). A reader who has an e-reader on loan is refused a loan of another e-reader.

#### Holds

- **R4** (`holds`). The page of an e-reader offers no hold.
- **R5** (`holds`). A request to put an e-reader on hold gets HTTP 409 and creates no hold.

#### End of the loan

- **R6** (`notices`). On the day before the loan of an e-reader ends, the service creates a notice for the reader.
- **R7** (`loans`). An e-reader returned after its loan ended adds a late day to the reader's account for each day. Late
  days of e-readers and of books form one count, and the borrowing limit of ADR-0006 R5 applies to that count.
- **R8** (`loans`). An e-reader that has not been returned 5 days after its loan ended is locked remotely.
- **R9** (`loans`). The remote lock of an e-reader is lifted when the device is returned to a branch.

#### Damaged devices

- **R10** (`loans`). An e-reader returned with a broken screen is not lent until a librarian returns it to lending.

### Justification

The short loan without renewal (R1, R2) and the ban on holds (R4, R5) both serve G1.

### Alternatives considered

- **A1. Treat each e-reader model as a title.** E-readers would then enter the queues of holds, and a queue for 12
  devices would be months long. R5 rejects holds on e-readers.
- **A2. Lend e-readers for 21 days, the same as books.** Most branches would be left without a device to lend (G1).
  Rejected by R1.

## Consequences

Negative:

- A reader cannot reserve an e-reader and has to find a branch that has one available (R4, R5). In return, no device
  waits for a pickup while another reader could borrow it (G1).
````

### Message to the user

I wrote `docs/adr/0009-e-reader-loans.md` with the status `Accepted`, based on the acceptance by @example-manager. No other file changes.

Some of your notes are handled differently from how they were worded:

- **Holds record:** the record has no rule that switches off the six rules of ADR-0004. They are about titles and copies, so they do not reach a device without a title. ADR-0009 R4 and ADR-0009 R5 state what happens instead.
- **Loan period record:** I read ADR-0006 R1, ADR-0006 R2, and ADR-0006 R3 as rules about books, as that record's title says, so none of them is replaced. ADR-0009 R1 and ADR-0009 R2 decide the period and renewal for e-readers.
- **Late days:** ADR-0006 R4 speaks of a copy, so ADR-0009 R7 states the late days of e-readers and puts them in the same count as those of books. ADR-0006 R5 already stops a reader at the limit from borrowing anything, so it needs no new rule.
- **Notices:** ADR-0009 R6 only says when the notice is created. ADR-0007 already governs how every notice is sent, so I did not repeat it.

Questions:

1. On what date was the decision accepted? Your notes give none, so I used today's date, 2026-12-24. Please correct it before the merge if it is wrong.
2. Does ADR-0006 cover only books, as I read it? If "a loan" there was meant to cover every item you lend, ADR-0006 R1 and ADR-0006 R2 conflict with the new record. They would then need replacements limited to books, in a separate record accepted together with this one.
3. What should happen when a remote lock fails, for example because the device is offline? The notes do not say, so the record leaves it to the implementer.

## Request 2

### File: docs/adr/0009-last-known-copies.md

````markdown
# Show the last known number of copies when the catalog service fails

## Status

Accepted

### Date

2026-12-24

## Context

The lending page shows the number of copies of a title and depends on the catalog service for it. The numbers come from
an export whose file format is described in sections 2 to 4 of the
[catalog export documentation](https://example.org/catalog-export).

## Decision

We will show the last known number of copies, with the time it was read, when the catalog service fails or is too slow
to answer. We will limit the age of that number with a setting.

### Terms

- **last known number**: the number of copies of a title that the lending service most recently read from the catalog
  service.
- **stops the start**: the process exits before it serves a request.

### Rules

#### Lending page

- **R1** (`loans`). When the catalog service answers with a status from 500 to 599, or does not answer within 2 seconds,
  the lending page shows the last known number and the time it was read, except for a number that is too old under R2.
- **R2** (`loans`). The lending page does not show a last known number that was read more than `CATALOG_STALE_HOURS`
  hours ago.

#### Setting

- **R3** (`loans`). `CATALOG_STALE_HOURS` accepts a number of hours from 1 to 24, and its default is 6. Any other value
  stops the start.

## Consequences

Negative:

- During a catalog failure, the page can show a number that has changed since it was read. In return, readers still see
  a number, and the time beside it shows how old it is (R1). R2 limits its age.
````

### Message to the user

I wrote `docs/adr/0009-last-known-copies.md` with the status `Accepted`, based on the acceptance by @example-manager. No other file changes. The link to the export format, sections 2 to 4, is in the Context section, because it is background and not a requirement of this decision.

I assumed that the lending page lives in `src/loans/`, so all three rules carry the `loans` layer. Please correct the tags if the page or its settings are elsewhere.

Questions:

1. On what date was the decision accepted? Your notes give none, so I used today's date, 2026-12-24. Please correct it before the merge if it is wrong.
2. What should the page show when the catalog service fails and there is no last known number, or the number is too old under ADR-0009 R2? The notes do not say, so the record leaves it to the implementer. If you want a specific result, such as "number of copies unknown", it should become a rule before the merge.
3. Did the team weigh other options, such as showing no number while the catalog service is down? The notes mention none, so the record has no "Alternatives considered" section. If you send me the options and why they lost, I can add them.
