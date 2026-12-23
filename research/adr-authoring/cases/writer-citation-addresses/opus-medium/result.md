## Request 1

### File: docs/adr/0009-e-reader-loans.md

````markdown
# Lend an e-reader for 14 days, with no holds and no renewals

## Status

Accepted

### Date

2026-12-23

### Related ADRs

- [ADR-0006: Lend a book for 21 days](0006-loan-period.md)

## Context

The libraries lend e-readers as well as books. An e-reader is a device with an inventory number. It is not a copy of a
title, so it has no queue of holds, and the loan period and the renewals in ADR-0006 R1 and ADR-0006 R2, which were
decided for books, do not cover it. The libraries have few devices: a single queue of holds could have to share 12 of
them.

### Goals

- **G1**. Keep e-readers circulating, so that branches have a device to lend.

## Decision

We will lend each e-reader as a device of its own, for 14 days, one per reader, with no holds and no renewals. We will
lock an e-reader that stays overdue, and keep one with a broken screen out of lending.

### Terms

- **e-reader**: a device for reading electronic books that the libraries lend under an inventory number. It is not a
  copy of a title.

### Rules

#### Loan

- **R1** (`loans`). A loan of an e-reader ends 14 days after the e-reader is handed out.
- **R2** (`loans`). A request to renew a loan of an e-reader is refused, and the end of the loan does not change.
- **R3** (`loans`). A reader who has an e-reader on loan is refused another e-reader until the first one is returned.

#### Holds

- **R4** (`holds`). A request for a hold on an e-reader gets HTTP 409 and creates no hold.
- **R5** (`holds`). The page of an e-reader offers no hold.

#### Overdue e-readers

- **R6** (`loans`). An e-reader returned after its loan ended adds a late day to the reader's account for each day, in
  the same count as the late days for books.
- **R7** (`loans`). An e-reader that is not returned within 5 days after its loan ended is locked remotely.
- **R8** (`loans`). The remote lock of an e-reader is lifted when the e-reader is returned to any branch.

#### Damaged e-readers

- **R9** (`loans`). An e-reader returned with a broken screen is not handed out again until a librarian returns it to
  lending.

#### Notice

- **R10** (`notices`). The day before a loan of an e-reader ends, the reader gets a notice about the end of the loan.

### Justification

A short loan that cannot be renewed brings each device back sooner, so more readers get a turn with it (R1, R2, G1).
Without holds, a returned device can be lent at once to a reader at the branch, instead of waiting for the next reader
in a queue (R4, R5, G1).

### Alternatives considered

- **A1. Treat each e-reader model as a title with a queue of holds.** Rejected by R4: the team expected a queue for 12
  devices to be months long (G1).
- **A2. Lend an e-reader for 21 days, the same period as a book.** Rejected by R1: the team expected it to leave most
  branches without a device to lend (G1).

## Consequences

Negative:

- A reader cannot reserve an e-reader and depends on finding one at a branch (R4). A reader who needs one for longer
  than 14 days has to return it first and may not get another (R1, R2). In return, the devices keep circulating (G1).
- A late e-reader can also stop a reader from borrowing books, because its late days count toward the limit in
  ADR-0006 R5 (R6).
````

### Message to the user

I wrote ADR-0009, "Lend an e-reader for 14 days, with no holds and no renewals", with the status `Accepted`. No existing record changes.

**How the earlier records relate to e-readers**

- **Holds record:** I did not list its six rules as exceptions. ADR-0004 is about titles and their queues, and ADR-0009 defines an e-reader as a device that is not a copy of a title. ADR-0009 R4 and ADR-0009 R5 ban the holds themselves.
- **Loan period and renewals:** I read ADR-0006 R1, ADR-0006 R2, and ADR-0006 R3 as rules about books, as your notes do. The Context of the new record says so for the first two, because their wording could be taken to cover any loan. ADR-0006 R3 depends on a title, so it needed no mention.
- **Late days:** ADR-0006 R4 speaks of "a copy", so it does not clearly cover a device. ADR-0009 R6 therefore adds late days for e-readers to the same count. ADR-0006 R5 already covers both kinds of loan as written.
- **Notices:** ADR-0007 covers every notice, so ADR-0009 R10 states only when this one is sent.

**Please check before you merge**

1. Was the decision accepted today? Your notes give no date, so I used 2026-12-23.
2. Which code renders the page of an e-reader? I tagged ADR-0009 R5 with `holds`, because the reading guide has no layer for pages that I know of.
3. Why did the team choose the remote lock, the limit of one e-reader per reader, and the handling of broken screens? Your notes give no reasons, so the Justification doesn't cover them. Send them to me and I will add them.
4. Do your existing records name an owner or approvers? I don't know of such headings, so the record does not name @example-manager. If the other records have them, add the account here too.

## Request 2

### File: docs/adr/0009-last-known-number-of-copies.md

````markdown
# Show the last known number of copies when the catalog service fails

## Status

Accepted

### Date

2026-12-23

## Context

The lending page shows the number of copies of a title and depends on the catalog service for it. The catalog service
can fail or respond slowly. The numbers come from an export, and sections 2 to 4 of the
[catalog export description](https://example.org/catalog-export) describe its file format.

## Decision

We will show the last known number of copies on the lending page, with the time it was read, when the catalog service
fails or does not answer in time. We will limit the age of that number with a setting.

### Terms

- **last known number**: the number of copies of a title that was read most recently.
- **stops the start**: the process exits before it serves a request.

### Rules

#### Lending page

- **R1** (`loans`). When the catalog service answers with a status from 500 to 599, or does not answer within 2 seconds,
  the lending page shows the last known number and the time it was read, within the age limit in R2.

#### Age limit

- **R2** (`loans`). The last known number is kept for the number of hours in `CATALOG_STALE_HOURS`, counted from the time
  it was read, and is not shown after that.
- **R3** (`loans`). `CATALOG_STALE_HOURS` accepts a number from 1 to 24, and its default is 6. A value outside that range
  stops the start.

### Justification

The lending page can still show a number of copies while the catalog service fails, and the time beside it shows how old
the number is (R1). The age limit keeps a long failure from leaving an ever older number on the page (R2, R3).

### Alternatives considered

No alternatives are recorded.

## Consequences

Negative:

- During a failure, the number on the page can be up to 24 hours old, depending on the setting, and can differ from the
  number of copies the library has (R2, R3). In return, the page still shows a number (R1).
- When the catalog service does not answer, the reader can wait 2 seconds before the last known number appears (R1).
````

### Message to the user

I wrote ADR-0009, "Show the last known number of copies when the catalog service fails", with the status `Accepted`. The Context links to sections 2 to 4 of the export description. No existing record changes.

**Please check before you merge**

1. What should the page show when there is no number to fall back on, because none was ever read or the last one is too old? Your notes don't say, so the record leaves it to whoever writes the code. If you want to decide it, tell me the behavior and I will add a rule. It is easiest to add now, because a rule added after the merge needs a new record.
2. Do the hours count from the time the number was read? I assumed so in ADR-0009 R2.
3. Was the decision accepted today? Your notes give no date, so I used 2026-12-23.
4. Why did the team choose this fallback, the 2 seconds, the range of 1 to 24 hours, and the default of 6, and did it consider other options? Your notes don't say. The Justification covers only what follows from the rules, and the record says that no alternatives are recorded.
5. Does the code that calls the catalog service and reads the setting live in `src/loans/`? I assumed so and tagged all three rules with `loans`.
6. Do your existing records name an owner or approvers? I don't know of such headings, so the record does not name @example-manager. If the other records have them, add the account here too.
