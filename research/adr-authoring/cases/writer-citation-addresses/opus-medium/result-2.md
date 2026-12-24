## Request 1

### File: docs/adr/0009-lend-e-readers.md

````markdown
# Lend an e-reader for 14 days, with no renewals and no holds

## Status

Accepted

### Date

2026-12-23

### Related ADRs

- [ADR-0004: Keep one queue of holds per title](0004-one-queue-per-title.md)
- [ADR-0006: Lend a book for 21 days](0006-loan-period.md)

## Context

The libraries lend e-readers as well as books. An e-reader is a single device with an inventory number, and there are
few devices for the number of branches and readers. The existing records on holds and on the loan period were written
for copies of a title.

### Goals

- **G1**. Keep the e-readers circulating among readers and branches.

## Decision

We will lend each e-reader as a single device for 14 days, one to a reader, with no renewals and no holds. We will send
a notice before the loan ends, count late days, lock an overdue e-reader, and keep a broken one out of lending.

### Terms

- **e-reader**: a reading device that the libraries lend and identify by an inventory number. It has no title, so it is
  not a copy in the sense of ADR-0004 or ADR-0006.

### Rules

#### Loan

- **R1** (`loans`). A loan of an e-reader ends 14 days after the e-reader is handed out.
- **R2** (`loans`). A request to renew a loan of an e-reader is refused, and the end of the loan does not change.
- **R3** (`loans`). A reader who has not returned an e-reader is not lent another e-reader.

#### Holds

- **R4** (`holds`). The page of an e-reader offers no hold.
- **R5** (`holds`). A hold request for an e-reader gets HTTP 409 and creates no hold.

#### Late return

- **R6** (`loans`). An e-reader returned after its loan ended adds late days to the reader's account. They are calculated
  as in ADR-0006 R4 and go into the same total as the late days for copies.
- **R7** (`loans`). An e-reader that is not returned 5 days after its loan ended is locked remotely.
- **R8** (`loans`). The lock on an e-reader is lifted when the e-reader is returned to a branch.

#### Broken screen

- **R9** (`loans`). An e-reader returned with a broken screen is not lent until a librarian returns it to lending.

#### Notice

- **R10** (`notices`). The day before a loan of an e-reader ends, the service creates a notice for the reader about the
  end of the loan.

### Justification

The short loan and the refusal of renewals bring each device back to a branch sooner (R1, R2). The ban on holds lets the
next reader borrow a returned device at once, instead of leaving it set aside for someone in a queue (R4, R5). All of
these rules keep the devices circulating (G1).

Late days for e-readers and for copies go into one total (R6), so the borrowing limit of ADR-0006 R5 counts both.

### Alternatives considered

- **A1. Treat each e-reader model as a title, with its e-readers as copies.** E-readers would then enter the queues of
  holds that ADR-0004 R2 is about. A queue for 12 devices would be months long (G1). Rejected by R5.
- **A2. Lend an e-reader for the same 21 days as a book.** Most branches would be left without a device to lend (G1).
  Rejected by R1.

## Consequences

Negative:

- A reader who finds no e-reader at a branch cannot reserve the next one and has to check again later (R4, R5). In
  return, no returned device waits for a pickup (G1).
- A reader who needs an e-reader for longer than one loan has to return it first and may find that another reader has
  borrowed it (R2). In return, other readers get a turn (G1).
- Late days from an e-reader can stop a reader from borrowing books, and late days from books can stop a reader from
  borrowing an e-reader (R6). In return, each reader has one total to follow.
````

### Message to the user

I wrote ADR-0009, "Lend an e-reader for 14 days, with no renewals and no holds", with status `Accepted`. No existing record changes.

**How it fits the existing records**

- **Holds:** the record defines an e-reader as a device with no title, so it is not a copy. ADR-0004 R1, ADR-0004 R2, ADR-0004 R3, ADR-0004 R4, ADR-0004 R5, and ADR-0004 R6 are about holds on titles and don't reach e-readers. I did not add a rule that says so.
- **Loan period:** I read ADR-0006 R1, ADR-0006 R2, and ADR-0006 R3 as rules about books, as the title of that record says. They stay in force for books, and nothing in them is replaced.
- **Late days:** ADR-0006 R4 speaks of a copy, so it does not cover an e-reader by itself. ADR-0009 R6 adds the late days for e-readers. ADR-0006 R5 already covers everything a reader borrows, so it needs no new rule.
- **Notices:** ADR-0009 R10 only says when the notice is created. ADR-0007 already covers how every notice is sent, so I did not repeat it.

**Please check before the merge, because the record is final after that**

1. On what date did @example-manager accept the decision? Your notes give none, so I used today's date, 2026-12-23.
2. Why did the team choose the remote lock, the limit of one e-reader per reader, and the handling of broken screens? Your notes give reasons only for the short loan, the lack of renewals, and the ban on holds. The Justification therefore gives no reason for ADR-0009 R3, ADR-0009 R7, ADR-0009 R8, or ADR-0009 R9.
3. Do your other records have an **Owner** or **Participants and approvers** heading? I left both out because I saw no sign of them. If they do, @example-manager belongs there as the approver.

## Request 2

### File: docs/adr/0009-last-known-number-of-copies.md

````markdown
# Show the last known number of copies when the catalog service fails

## Status

Accepted

### Date

2026-12-23

## Context

The lending page shows the number of copies of a title, which it gets from the catalog service. The service can fail or
respond slowly. The numbers come from an export of the catalog, and sections 2 to 4 of the
[catalog export description](https://example.org/catalog-export) describe its file format.

## Decision

We will show the last known number of copies, with the time it was read, when the catalog service fails or does not
answer in time. We will keep that number for a limited time that a setting controls.

### Terms

- **last known number**: the number of copies of a title from the most recent successful read of the catalog service.
- **stops the start**: the process exits before it serves a request.

### Rules

- **R1** (`loans`). When the catalog service answers with a status from 500 to 599, or does not answer within 2 seconds,
  the lending page shows the last known number and the time it was read, as long as R2 keeps that number.
- **R2** (`loans`). The last known number is kept for the number of hours in `CATALOG_STALE_HOURS`, counted from the time
  it was read, and is not shown after that.
- **R3** (`loans`). `CATALOG_STALE_HOURS` is a number from 1 to 24, and its default is 6. Any other value stops the
  start.

### Justification

No reasons were recorded with the decision. The following effects are inferred from the rules:

- The lending page still shows a number during a short failure of the catalog service, and the time next to it shows the
  reader how old the number is (R1).
- The limit on the setting keeps the page from showing a number that is more than a day old (R2, R3).

### Alternatives considered

None were recorded.

## Consequences

Negative:

- During a failure, the number on the page can differ from the real one, by up to `CATALOG_STALE_HOURS` hours of changes
  (R2). In return, the reader sees a dated number instead of none.
- When the catalog service does not answer, the reader waits up to 2 seconds before the last known number appears (R1).
````

### Message to the user

I wrote ADR-0009, "Show the last known number of copies when the catalog service fails", with status `Accepted`. The Context links to sections 2 to 4 of <https://example.org/catalog-export> for the file format.

**Please check before the merge, because the record is final after that**

1. What should the lending page show when the catalog service fails and no number is kept, because the title was never read or the number has expired? Your notes don't cover this case, so ADR-0009 leaves it to whoever writes the code. If you want a fixed answer, such as "number unknown", I will add a rule.
2. Why was this chosen, and did the team consider other options? Your notes give neither. The Justification is marked as inferred from the rules, and **Alternatives considered** says that none were recorded.
3. On what date did @example-manager accept the decision? Your notes give none, so I used today's date, 2026-12-23.
4. Is the code of the lending page in `src/loans/`? I assumed so and tagged all three rules `loans`. If it is elsewhere, the tags need to change.
5. Do your other records have an **Owner** or **Participants and approvers** heading? I left both out because I saw no sign of them. If they do, @example-manager belongs there as the approver.

I also made two details explicit. In ADR-0009 R2, the hours count from the time the number was read. In ADR-0009 R3, a value that is not a number stops the start, just as a number outside the range does.
