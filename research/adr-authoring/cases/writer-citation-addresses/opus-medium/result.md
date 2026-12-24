## Request 1

### File: docs/adr/0009-lend-e-readers-for-14-days.md

````markdown
# Lend e-readers for 14 days, one per reader, without renewals or holds

## Status

Accepted

### Date

2026-12-24

### Related ADRs

- [ADR-0004: Keep one queue of holds per title](0004-one-queue-per-title.md)
- [ADR-0006: Lend a book for 21 days](0006-loan-period.md)

## Context

The libraries lend e-readers as well as books. An e-reader has no title and no queue of holds, so ADR-0004 does not
apply to it. ADR-0006 R1, ADR-0006 R2, and ADR-0006 R3 do not apply to it either, because they are about loans of books.

### Goals

- **G1**. Keep the e-readers circulating among readers and branches.

## Decision

We will lend an e-reader for 14 days, one per reader, with no renewal and no hold. We will lock an e-reader that stays
overdue, and take one with a broken screen out of lending.

### Terms

- **e-reader**: an electronic reading device that the libraries lend under its own inventory number. It is not a copy of
  a title.
- **e-reader loan**: the loan of one e-reader to one reader.

### Rules

#### Loans

- **R1** (`loans`). An e-reader loan ends 14 days after the e-reader is handed out.
- **R2** (`loans`). An e-reader loan is never renewed.
- **R3** (`loans`). A reader who has an e-reader on loan cannot borrow another e-reader until the first one is returned.
- **R4** (`loans`). An e-reader returned after its loan ended adds a late day to the reader's account for each day after
  the end of the loan. The account keeps one count of late days for books and e-readers together.

#### Holds

- **R5** (`holds`). The page of an e-reader offers no hold.
- **R6** (`holds`). A hold request for an e-reader gets HTTP 409.

#### End of the loan

- **R7** (`notices`). On the day before an e-reader loan ends, the service creates a notice to the reader about the end
  of the loan.
- **R8** (`loans`). When an e-reader is not back at a branch 5 days after its loan ended, the service locks the e-reader
  remotely.
- **R9** (`loans`). When a locked e-reader is back at a branch, the service lifts the lock.

#### Broken screens

- **R10** (`loans`). An e-reader returned with a broken screen is not lent until a librarian returns it to lending.

### Justification

The short loan, the ban on renewals, and the ban on holds all serve G1 (R1, R2, R5, R6). One count of late days lets
the limit in ADR-0006 R5 cover books and e-readers together (R4).

### Alternatives considered

- **A1. Treat each e-reader model as a title.** Rejected by R5 and R6: e-readers would have joined the queues of holds,
  and a queue for 12 devices would be months long (G1).
- **A2. Lend e-readers for the same 21 days as books.** Rejected by R1: most branches would have been left without a
  device to lend (G1).
````

### Message to the user

I wrote ADR-0009 for e-reader lending as `Accepted`, with no open points. No other file changes, and ADR-0004, ADR-0006, and ADR-0007 stay as they are.

Please check these points:

- **Books-only rules:** The Context says that ADR-0004 as a whole, and ADR-0006 R1, ADR-0006 R2, and ADR-0006 R3, do not apply to e-readers. I read those three loan rules as covering books only, as the title of ADR-0006 says, so nothing in that record is replaced.
- **Late days:** ADR-0006 R4 speaks of a "copy", which an e-reader is not, so ADR-0009 R4 states the late days for e-readers. It also keeps one count for both. The 30-day limit in ADR-0006 R5 then covers both without a new rule.
- **Notices:** ADR-0009 R7 decides only when the notice is created. ADR-0007 already covers how every notice is sent, so I did not repeat it.
- **Layers:** I had no code to read, so I assigned the remote lock to `loans` and the e-reader page's missing hold option to `holds`. Correct the tags if that code belongs elsewhere.
- **Approver:** The record does not name @example-manager, because I saw no sign that your records have an owner or approver field. If they do, add the account there.

One question: on what date did the lending manager accept the decision? Your notes give none, so I used today's date, 2026-12-24. Please correct it before the merge if it is wrong.

## Request 2

### File: docs/adr/0009-show-last-known-copies.md

````markdown
# Show the last known number of copies when the catalog service fails

## Status

Accepted

### Date

2026-12-24

## Context

The lending page shows the number of copies and depends on the catalog service for it. The numbers come from an export,
and sections 2 to 4 of the [catalog export description](https://example.org/catalog-export) describe its file format.

## Decision

We will show the last known number of copies, with the time it was read, when the catalog service fails or is too slow.
We will keep that number for a limited, configurable number of hours.

### Terms

- **last known number**: the number of copies that the service most recently read from the catalog.
- **stops the start**: the process exits before it serves a request.

### Rules

#### Lending page

- **R1** (`loans`). When the catalog service answers with a status from 500 to 599, or does not answer within 2 seconds,
  the lending page shows the last known number and the time it was read, provided that R2 still keeps that number.

#### Age of the number

- **R2** (`loans`). The service keeps the last known number for `CATALOG_STALE_HOURS` hours after it was read, and no
  longer.
- **R3** (`loans`). `CATALOG_STALE_HOURS` accepts a value from 1 to 24, and its default is 6. A value outside that range
  stops the start.
````

### Message to the user

I wrote ADR-0009 for the catalog fallback as `Accepted`, with no open points. No other file changes.

Please check these points:

- **Export format:** The Context links to sections 2 to 4 of the export description. I have not opened that page.
- **Layer:** I assigned all three rules to `loans`, because the reading guide has no layer for the catalog. Correct the tags if the lending page or the catalog client lives elsewhere.
- **Reasons:** Your notes do not say why you chose this fallback or what else you considered, so the record has no Justification or Alternatives section. If you send me the reasons, I can add them before the merge.
- **Approver:** The record does not name @example-manager, because I saw no sign that your records have an owner or approver field. If they do, add the account there.

Two questions:

1. What should the lending page show when the catalog service fails and there is no number to show, because it has expired or was never read? The notes do not cover this, so the record leaves it to whoever writes the code. If the lending manager wants a specific result, such as "number of copies unknown", it should become a rule before the merge, because an accepted record takes no new rules afterward.
2. On what date did the lending manager accept the decision? Your notes give none, so I used today's date, 2026-12-24. Please correct it before the merge if it is wrong.
