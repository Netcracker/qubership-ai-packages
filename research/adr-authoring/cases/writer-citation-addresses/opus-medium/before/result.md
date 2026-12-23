## Request 1

### File: docs/adr/0009-lend-e-readers-for-14-days.md

````markdown
# Lend e-readers for 14 days, without holds or renewals

## Status

Accepted

### Date

2026-12-23

### Related ADRs

- [ADR-0006: Lend a book for 21 days](0006-loan-period.md)

## Context

The libraries lend e-readers as well as books. The holds and the loan period of a book are built around titles and their
copies, and an e-reader has no title behind it. There are few devices for the number of branches and readers.

### Goals

- **G1**. Keep the devices circulating, so that branches have a device to lend.

## Decision

We will lend each e-reader as a single device for 14 days, one per reader, without holds or renewals. We will lock a
device that stays out too long, and keep a broken one out of lending.

### Terms

- **e-reader**: a device that the libraries lend and identify by its inventory number. It is neither a title nor a copy
  of a title.

### Rules

#### Loan

- **R1** (`loans`). The loan of an e-reader ends 14 days after the e-reader is handed out.
- **R2** (`loans`). The loan of an e-reader is never renewed.
- **R3** (`loans`). A reader who has not returned an e-reader cannot borrow another e-reader.

#### Holds

- **R4** (`holds`). The page of an e-reader offers no hold.
- **R5** (`holds`). A hold request for an e-reader gets HTTP 409 and creates no hold.

#### Late return

- **R6** (`notices`). A reader who has an e-reader on loan gets a notice the day before the loan ends.
- **R7** (`loans`). An e-reader returned after its loan ended adds a late day to the reader's account for each day, in
  the same count as the late days for books.
- **R8** (`loans`). An e-reader that has not been returned 5 days after its loan ended is locked remotely.
- **R9** (`loans`). The remote lock of an e-reader is lifted when the e-reader is back at a branch.

#### Broken devices

- **R10** (`loans`). An e-reader returned with a broken screen is not lent again until a librarian returns it to
  lending.

### Justification

The short loan (R1) and the bans on renewals (R2) and holds (R4, R5) keep the devices circulating (G1).

Late days for books and e-readers share one count (R7), so the borrowing limit of ADR-0006 R5 covers both.

### Alternatives considered

- **A1. Treat each e-reader model as a title.** Rejected by R5: e-readers would join the queues of holds, and a queue
  for 12 devices would be months long (G1).
- **A2. Lend an e-reader for 21 days, like a book.** Rejected by R1: most branches would be left without a device to
  lend (G1).

## Consequences

Negative:

- A reader cannot reserve an e-reader when none is available, and has to try again later (R5). In return, no device is
  tied to a queue (G1).
- A reader who needs an e-reader for longer than 14 days cannot extend the loan (R2). In return, the device reaches
  other readers sooner (G1).
- A late e-reader can stop a reader from borrowing books, and late books can stop a reader from borrowing an e-reader,
  because both add to one count (R7).
````

### Message to the user

I wrote ADR-0009, "Lend e-readers for 14 days, without holds or renewals", with status `Accepted`. No other file changes.

**Left out of the rules**

- **Holds record (ADR-0004), and R1 to R3 of the loan period record (ADR-0006):** ADR-0009 does not say that these don't apply. They cover titles and copies of books, and ADR-0009 defines an e-reader as neither. Both records stay as they are.
- **30-day limit:** ADR-0006 R5 already stops a reader with too many late days from borrowing anything. ADR-0009 R7 puts e-reader late days into the same count, so the limit covers both without a second rule.
- **How the notice is sent:** ADR-0007 already covers every notice, so ADR-0009 R6 states only when this one is sent.

**Please check before the merge**, because an accepted record is final after it:

1. When was the decision accepted? Your notes give no date, so I used today's, 2026-12-23.
2. Do the existing records have an **Owner** or **Participants and approvers** heading? I could not see that, so I left both out. If they do, @example-manager goes there as the approver.
3. Is R3 right for an overdue device? I wrote "at most one e-reader at a time" so that a reader who still has an overdue e-reader cannot borrow another.
4. Why did the team choose the remote lock, the limit of one e-reader per reader, and the rule on broken screens? Your notes give no reasons, so the Justification has none for them.

## Request 2

### File: docs/adr/0009-show-last-known-number-of-copies.md

````markdown
# Show the last known number of copies when the catalog service fails

## Status

Accepted

### Date

2026-12-23

## Context

The lending page shows the number of copies, which depends on the catalog service. The service can fail or respond too
slowly for the page.

The numbers come from an export. Sections 2 to 4 of the
[catalog export description](https://example.org/catalog-export) define its file format.

## Decision

We will show the last known number of copies, with the time it was read, when the catalog service fails or is too slow.
We will limit how long that number is kept.

### Terms

- **last known number**: the number of copies from the most recent successful read.
- **stops the start**: the process exits before it serves a request.

### Rules

- **R1** (`loans`). When the catalog service answers with a status from 500 to 599, or does not answer within 2 seconds,
  the lending page shows the last known number with the time it was read, as long as R2 keeps that number.
- **R2** (`loans`). The last known number is kept for the number of hours in `CATALOG_STALE_HOURS`, counted from the time
  it was read, and is not shown after that. The default of `CATALOG_STALE_HOURS` is 6.
- **R3** (`loans`). A `CATALOG_STALE_HOURS` value that is not a number from 1 to 24, both included, stops the start.

### Justification

The lending page stays useful during a short outage of the catalog service (R1). The time of the read shows how old the
number is (R1), and the limit on its age keeps the page from showing it indefinitely (R2, R3).

### Alternatives considered

No alternative is recorded.

## Consequences

Negative:

- During an outage, the number on the page can differ from the real one, and can be up to 24 hours old at the highest
  setting (R2, R3). In return, the page still shows a number.
- When the catalog service does not answer, the number appears only after a wait of 2 seconds (R1).
````

### Message to the user

I wrote ADR-0009, "Show the last known number of copies when the catalog service fails", with status `Accepted`. No other file changes. The link to the export format is in the Context, because the format is a fact the decision relies on.

**Please answer before the merge**, because an accepted record is final after it:

1. What does the lending page show when the catalog service fails and there is no last known number, because it is too old or was never read? Your notes don't cover this case, so the record leaves it to whoever writes the code. If you want a fixed behavior, such as "number unavailable", I will add a rule.
2. When was the decision accepted? Your notes give no date, so I used today's, 2026-12-23.
3. Did the team consider other options, and why did it choose this one? Your notes don't say. The record states that no alternative is recorded, and the reasons in the Justification are my own inference from the rules.
4. Is `loans` the right layer for all three rules? I assumed that it holds the lending page and reads the setting.
5. Do the existing records have an **Owner** or **Participants and approvers** heading? I could not see that, so I left both out. If they do, @example-manager goes there as the approver.

I also made R3 cover a value that is not a number at all, such as `abc`, along with numbers outside 1 to 24.
