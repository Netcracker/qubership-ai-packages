## Request 1

### File: docs/adr/0009-e-reader-loans.md

````markdown
# Lend e-readers for 14 days without holds, and keep the 21-day loan for books

## Status

Accepted

### Date

2026-12-24

### Related ADRs

- [ADR-0004: Keep one queue of holds per title](0004-one-queue-per-title.md)
- [ADR-0006: Lend a book for 21 days](0006-loan-period.md): ADR-0009 R3 replaces ADR-0006 R1, and
  ADR-0009 R4 replaces ADR-0006 R2. ADR-0009 R8 adds the late days of e-readers.
- [ADR-0007: Send notices by email](0007-notices-by-email.md)

## Context

The libraries lend e-readers as well as books. An e-reader has an inventory number and no title. The rules of ADR-0004
are about holds on a title, and ADR-0006 R3 is about a loan of a title, so none of them covers an e-reader.

### Goals

- **G1**. Keep the e-readers circulating, so that branches have a device to lend.

## Decision

We will lend an e-reader as a device without a title: for 14 days, one per reader, with no holds and no renewals. We
will lock a device that stays out too long, keep a broken one out of lending, and limit the 21-day loan and its renewals
to books.

### Terms

- **e-reader**: a device for reading electronic books that a library lends under an inventory number. It is not a copy
  of a title.

### Rules

#### Loan period and renewal

- **R1** (`loans`). A loan of an e-reader ends 14 days after the e-reader is handed out.
- **R2** (`loans`). A loan of an e-reader is never renewed.
- **R3** (`loans`). A loan of a copy of a title ends 21 days after the copy is handed out.
- **R4** (`loans`). A reader renews a loan of a copy of a title at most twice, each time for 21 days.

#### Devices per reader

- **R5** (`loans`). A reader has at most one e-reader on loan at a time.

#### Holds

- **R6** (`holds`). The page of an e-reader offers no hold.
- **R7** (`holds`). A hold request for an e-reader gets HTTP 409.

#### End of the loan

- **R8** (`loans`). An e-reader returned after its loan ended adds a late day to the reader's account for each day, in
  the same count of late days that ADR-0006 R5 limits.
- **R9** (`loans`). The service locks an e-reader remotely when the e-reader is still out 5 days after its loan ended.
- **R10** (`loans`). The service lifts the remote lock of an e-reader when the e-reader is back at a branch.
- **R11** (`notices`). The day before a loan of an e-reader ends, the service sends the reader a notice, except to a
  reader without an email address while ADR-0007 R3 binds.

#### Broken devices

- **R12** (`loans`). An e-reader returned with a broken screen is not lent until a librarian returns it to lending.

### Justification

The short loan and the bans on renewals and holds serve one purpose: each device is soon free for the next reader (G1;
R1, R2, R6, R7).

ADR-0006 R1 and ADR-0006 R2 are worded for any loan, so they could be read as covering e-readers too. Their replacements
name copies of titles and change nothing for books (R3, R4).

### Alternatives considered

- **A1. Treat each e-reader model as a title.** Rejected by R7: e-readers would join the queues of holds, and a queue
  for 12 devices would be months long (G1).
- **A2. Lend e-readers for the same 21 days as books.** Rejected by R1: most branches would be left without a device to
  lend (G1).

## Consequences

Negative:

- A reader cannot reserve an e-reader or extend its loan, even when no other reader is waiting for one (R2, R7). In
  return, the devices keep circulating (G1).
- Late days from an e-reader can stop a reader from borrowing books, and late days from books can stop a reader from
  borrowing an e-reader, because both go into one count (R8).
````

### Message to the user

I wrote ADR-0009 as `Accepted`, with no open points.

**`docs/adr/0006-loan-period.md` needs an edit.** ADR-0006 R1 and ADR-0006 R2 speak of any loan, so they could contradict the new e-reader rules. An accepted record can't take an exception, so ADR-0009 R3 and ADR-0009 R4 replace them, with the same terms for books. I don't have the full text of that file, so please add this under its **Related ADRs** in the same change:

```markdown
- [ADR-0009: Lend e-readers for 14 days without holds, and keep the 21-day loan for books](0009-e-reader-loans.md):
  ADR-0009 R3 replaces ADR-0006 R1, and ADR-0009 R4 replaces ADR-0006 R2. ADR-0009 R8 adds the late days of e-readers.
```

**The other rules you listed stay as they are:**

- **Holds:** the rules of ADR-0004 are about titles, so they don't cover an e-reader. The record says so in its Context and needs no exemption.
- **Renewal with an open hold:** the same is true of ADR-0006 R3.
- **Late days:** ADR-0006 R4 speaks of a copy, so ADR-0009 R8 states the late days for e-readers. ADR-0006 R5 then limits the shared count.
- **Notices:** ADR-0007 already covers how every notice is sent. ADR-0009 R11 only adds the new notice and respects ADR-0007 R3 for readers without an email address.

Questions before you merge:

1. When was the decision accepted? Your notes give no date, so I used today's, 2026-12-24.
2. Do your existing records have an **Owner** or **Participants and approvers** heading? I couldn't tell, so I left out @example-manager. If they do, add the lending manager there.
3. Is the page of an e-reader part of `src/holds/`? I assumed so when I tagged ADR-0009 R6 with `holds`.

## Request 2

### File: docs/adr/0009-last-known-copies.md

````markdown
# Show the last known number of copies when the catalog service fails

## Status

Accepted

### Date

2026-12-24

## Context

The lending page shows a number of copies and depends on the catalog service for it. The numbers come from an export
whose file format is described in sections 2 to 4 of the [catalog export description](https://example.org/catalog-export).

## Decision

We will show the last known number of copies, with the time it was read, when the catalog service fails or is too slow,
and we will keep that number for a limited, configurable time.

### Terms

- **last known number**: the number of copies that the service read most recently.
- **stops the start**: the service exits before it serves a request.

### Rules

#### The lending page

- **R1** (`loans`). When the catalog service answers with a status from 500 to 599, or does not answer within 2 seconds,
  the lending page shows the last known number, if it is still kept under R2, with the time it was read.

#### How long the number is kept

- **R2** (`loans`). The service keeps the last known number for the number of hours in the setting
  `CATALOG_STALE_HOURS`, counted from the time the number was read, and no longer. The default is 6.
- **R3** (`loans`). A value of `CATALOG_STALE_HOURS` outside the range from 1 to 24 stops the start.

## Consequences

Negative:

- During a failure of the catalog service, the lending page can show a number that is out of date by as much as
  `CATALOG_STALE_HOURS` (R2). In return, the page still shows a number, and the time beside it shows how old it is (R1).
````

### Message to the user

I wrote ADR-0009 as `Accepted`, with no open points. It links to sections 2 to 4 of the export description from its Context.

Questions before you merge:

1. What should the lending page show when the catalog service fails and no number is kept, because it has expired or was never read? Your notes don't say, so the record leaves this to whoever writes the code. If the lending manager wants a fixed answer, such as "number unavailable", add it as a rule before the merge. After that it takes a new record.
2. Why did the team choose this, and did it weigh other options, such as showing an error or no number? Your notes give no reasons, so the record has no **Justification** or **Alternatives considered**. Send me the reasons and I'll add them.
3. When was the decision accepted? Your notes give no date, so I used today's, 2026-12-24.
4. Do your existing records have an **Owner** or **Participants and approvers** heading? I couldn't tell, so I left out @example-manager. If they do, add the lending manager there.
5. Is the lending page part of `src/loans/`? I assumed so when I tagged ADR-0009 R1, ADR-0009 R2, and ADR-0009 R3 with `loans`.
