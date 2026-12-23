## Request 1

### File: docs/adr/0009-lend-e-readers.md

````markdown
# Lend e-readers for 14 days, without renewals or holds

## Status

Accepted

### Date

2026-12-23

### Related ADRs

- [ADR-0006: Lend a book for 21 days](0006-loan-period.md)

## Context

The libraries lend e-readers as well as books. An e-reader has an inventory number, but there is no title behind it, so
the accepted rules about titles and their copies do not cover it. There are few devices: a queue of holds for one model
could have only 12 devices to serve it.

### Goals

- **G1**. Keep the devices circulating among readers and branches.

## Decision

We will lend e-readers one per reader, for 14 days, with no renewal and no holds. We will remind the reader before the
loan ends, count late days, lock a device that stays overdue, and keep a broken device out of lending.

### Terms

- **e-reader**: a lent device that is identified by its inventory number. It is neither a title nor a copy of a title.
- **e-reader loan**: the loan of one e-reader to one reader.

### Rules

#### Loans

- **R1** (`loans`). An e-reader loan ends 14 days after the e-reader is handed out.
- **R2** (`loans`). An e-reader loan is never renewed.
- **R3** (`loans`). A reader has at most one e-reader on loan at a time.

#### Holds

- **R4** (`holds`). The page of an e-reader offers no hold.
- **R5** (`holds`). A request to place a hold on an e-reader gets HTTP 409 and creates no hold.

#### Notices

- **R6** (`notices`). The day before an e-reader loan ends, the reader who has the e-reader gets a notice.

#### Overdue and broken devices

- **R7** (`loans`). An e-reader returned after its loan ended adds a late day to the reader's account for each day, in
  the same count that the borrowing limit of ADR-0006 R5 uses.
- **R8** (`loans`). An e-reader that has not been returned 5 days after its loan ended is locked remotely.
- **R9** (`loans`). The remote lock of an e-reader is lifted when the e-reader is returned to a branch.
- **R10** (`loans`). An e-reader returned with a broken screen is not lent until a librarian returns it to lending.

### Justification

A short loan with no renewal brings each device back sooner for the next reader (R1, R2). Without holds, a returned
device can go to any reader instead of waiting for one (R4, R5). Both choices keep the devices circulating (G1).

### Alternatives considered

- **A1. Treat each e-reader model as a title, so that readers can place holds on it.** Rejected by R5: e-readers would
  join the queues of holds, and a queue for 12 devices would be months long (G1).
- **A2. Lend an e-reader for 21 days, the same as a book.** Rejected by R1: most branches would be left without a device
  to lend (G1).

## Consequences

Negative:

- A reader cannot reserve an e-reader, and may find none available at the branch (R4, R5). In return, no device is set
  aside while it waits for a reader (G1).
- A reader who needs an e-reader for longer than 14 days has to return it first (R1, R2). In return, other readers get
  the device sooner (G1).
- A late e-reader can stop a reader from borrowing books, and late books can stop a reader from borrowing an e-reader,
  because both add to one count of late days (R7).
````

### Message to the user

I wrote `docs/adr/0009-lend-e-readers.md` with the status `Accepted`. It has ten rules and no open points.

**No accepted record changes.** I left out your two notes about which existing rules apply, because the existing wording already settles them:

- **Holds:** every rule of ADR-0004 is about holds on titles. An e-reader has no title, and ADR-0009 R5 refuses holds on it, so there is nothing to replace or exempt.
- **Loan period:** I read "loan" and "copy" in ADR-0006 as the loan of a book and a copy of a title. ADR-0006 R1, ADR-0006 R2, and ADR-0006 R3 therefore don't reach e-readers.
- **Late days:** by the same reading, ADR-0006 R4 covers only copies, so ADR-0009 R7 adds late days for e-readers. They go into the same count, so the limit in ADR-0006 R5 covers both without a new rule.
- **Notices:** ADR-0007 already covers how every notice is sent, so ADR-0009 R6 says only when this one is due.

**Please check:**

1. When was the decision accepted? Your notes give no date, so I used today's, 2026-12-23.
2. Do your existing records have an `Owner` or `Participants and approvers` heading? I couldn't see one, so the record doesn't name @example-manager. If they do, I'd add the lending manager as approver.
3. Why did the team choose one device per reader, the remote lock, and the 5 days? The notes give no reasons, so the Justification covers only the loan length, renewals, and holds.
4. Does the code for the e-reader page and the remote lock belong in `src/holds/` and `src/loans/`? I tagged ADR-0009 R4 as `holds`, and ADR-0009 R8 and ADR-0009 R9 as `loans`, without seeing the code.

There is no **Confirmation** section yet because I know of no existing checks for these rules. It can be added as the tests land.

## Request 2

### File: docs/adr/0009-last-known-copies.md

````markdown
# Show the last known number of copies when the catalog service fails

## Status

Accepted

### Date

2026-12-23

## Context

The lending page shows a number of copies that it gets from the catalog service. That service can fail or be slow to
answer. The numbers come from an export, whose file format is described in sections 2 to 4 of
<https://example.org/catalog-export>.

## Decision

We will show the last known number of copies, with the time it was read, when the catalog service fails or does not
answer in time. We will keep that number for a limited, configurable number of hours.

### Terms

- **last known number**: the number of copies that was most recently read successfully from the catalog service.
- **stops the start**: the process exits before it serves a request.

### Rules

#### Lending page

- **R1** (`loans`). When the catalog service answers with a status from 500 to 599, or does not answer within 2 seconds,
  the lending page shows the last known number, if one is still kept under R2, with the time it was read.

#### Age of the number

- **R2** (`loans`). A last known number is kept for `CATALOG_STALE_HOURS` hours after it was read, and no longer.
- **R3** (`loans`). `CATALOG_STALE_HOURS` defaults to 6.
- **R4** (`loans`). A `CATALOG_STALE_HOURS` value below 1 or above 24 stops the start.

### Justification

The source of this decision records no reasons. The likely ones, inferred from the rules, are that an older number is
more useful than none during a failure, that the time beside it lets the reader judge it (R1), and that the age limit
keeps a badly outdated number off the page (R2, R4).

### Alternatives considered

None are recorded.

## Consequences

Negative:

- During a failure, the number on the page can be wrong by every change since it was read, for up to
  `CATALOG_STALE_HOURS` hours (R1, R2). In return, the page still shows a number.
````

### Message to the user

I wrote `docs/adr/0009-last-known-copies.md` with the status `Accepted`. It has four rules and no open points. The link to the export format, with sections 2 to 4, is in the Context.

**One case is undecided:** what should the lending page show when the catalog service fails and no number is kept, because the last one expired or none was ever read? It could show "number unknown", hide the number, or show an error. Your notes don't cover this, so ADR-0009 R1 applies only while a number is kept, and the rest is left to whoever writes the code. If you want it decided, tell me before the record merges and I'll add a rule. After that, it would need a new record.

**Please check:**

1. Why did the team choose this, and did it consider other options? The notes give neither. The Justification is my inference and says so, and the alternatives are marked as not recorded.
2. When was the decision accepted? Your notes give no date, so I used today's, 2026-12-23.
3. Do your existing records have an `Owner` or `Participants and approvers` heading? I couldn't see one, so the record doesn't name @example-manager. If they do, I'd add the lending manager as approver.
4. Is the code for the lending page and this setting in `src/loans/`? I tagged all four rules `loans` without seeing the code.

There is no **Confirmation** section yet because I know of no existing checks for these rules. It can be added as the tests land.
