## Request 1

### File: docs/adr/0009-lend-e-readers-for-14-days.md

````markdown
# Lend an e-reader as a device for 14 days, with no holds and no renewals

## Status

Accepted

### Date

2026-12-23

### Related ADRs

- [ADR-0006: Lend a book for 21 days](0006-loan-period.md)

## Context

The libraries lend e-readers as well as books. A book on loan is a copy of a title. An e-reader has no title behind it,
only an inventory number of its own. There are few devices: a model can have 12 of them for all branches.

### Goals

- **G1**. Keep e-readers circulating, so that branches have a device to lend.

## Decision

We will lend an e-reader as a device, not as a copy of a title: for 14 days, with no holds and no renewals, and at most
one to a reader at a time. We will treat late days for an e-reader like late days for a book, remind the reader before
the loan ends, lock an overdue device, and keep a device with a broken screen out of lending.

### Terms

- **e-reader**: a reading device that the libraries lend under its own inventory number. It is not a copy of a title.

### Rules

#### Loan

- **R1** (`loans`). The loan of an e-reader ends 14 days after the e-reader is handed out.
- **R2** (`loans`). A request to renew the loan of an e-reader is refused, and the end of the loan does not change.
- **R3** (`loans`). A reader who has an e-reader on loan cannot borrow another e-reader.
- **R4** (`notices`). The day before the loan of an e-reader ends, the reader gets a notice that the loan is about to
  end.

#### Holds

- **R5** (`holds`). The page of an e-reader offers no hold.
- **R6** (`holds`). A hold request for an e-reader gets HTTP 409 and creates no hold.

#### Late return

- **R7** (`loans`). An e-reader returned after its loan ended adds a late day to the reader's account for each day, in
  the same count that the borrowing limit of ADR-0006 R5 uses.
- **R8** (`loans`). An e-reader that is not back at a branch 5 days after its loan ended is locked remotely.
- **R9** (`loans`). The remote lock of an e-reader is lifted when the e-reader is back at a branch.

#### Damage

- **R10** (`loans`). An e-reader returned with a broken screen is not lent again until a librarian returns it to
  lending.

### Justification

The short loan (R1), the refusal of renewals (R2), and the ban on holds (R5, R6) keep the devices circulating (G1). With
no renewal, a reader cannot extend the short loan. With no holds, a returned device can go to the next reader who asks
for one, instead of waiting for a pickup.

### Alternatives considered

- **A1. Treat each e-reader model as a title.** Rejected by R6: e-readers would join the queues of holds, and a queue for
  12 devices would be months long (G1).
- **A2. Lend an e-reader for 21 days, as long as a book.** Rejected by R1: most branches would be left without a device
  to lend (G1).

## Consequences

Negative:

- A reader cannot reserve an e-reader and has to find one that is available (R5, R6). In return, no device is tied up in
  a queue (G1).
- A reader who needs an e-reader for longer than 14 days has to return it first (R1, R2). In return, the device becomes
  available to other readers sooner (G1).
- Late days from an e-reader can stop a reader from borrowing books, and late days from books can stop a reader from
  borrowing an e-reader (R7). In return, one count covers everything the reader borrows.
````

### Message to the user

I wrote ADR-0009, "Lend an e-reader as a device for 14 days, with no holds and no renewals", with the status `Accepted`. No other file changes.

**Notes that are not rules in the record**

- **Holds record (ADR-0004).** I left out the statement that its six rules do not apply. They govern holds on titles, an e-reader has no title, and R6 refuses every hold request for one. ADR-0004 needs no exception and stays as it is.
- **Loan period record (ADR-0006), R1 to R3.** I left out the same statement here. That record is about books, and its rules speak of copies and titles, so nothing in it is replaced.
- **Loan period record, R4 and R5.** R4 speaks of a "copy", which an e-reader is not, so the new R7 states the late days for e-readers. R5 already covers all late days on the account and all borrowing. R7 puts the late days of an e-reader into that same count.
- **How the notice is sent.** ADR-0007 covers every notice, so the new R4 only says when this one is sent.

**Questions**

1. On what date did @example-manager accept the decision? The notes give none, so I used today's date, 2026-12-23. Please correct it if the decision was accepted earlier.
2. Why did the team choose the limit of one e-reader per reader, the remote lock after 5 days, and the rule for broken screens? The notes give no reasons, so the Justification does not cover R3 and R8 to R10. It is best to add the reasons before the merge, because an accepted record is final after that.
3. Do your existing records have the headings **Owner** or **Participants and approvers**? I could not tell, so I left them out, and the record does not name @example-manager. If they do, should @example-manager go under both?

## Request 2

### File: docs/adr/0009-show-last-known-number-of-copies.md

````markdown
# Show the last known number of copies when the catalog service fails

## Status

Accepted

### Date

2026-12-23

## Context

The lending page shows the number of copies of a title, which it gets from the catalog service. The service can answer
with a server error, answer late, or not answer at all. The numbers come from an export, and sections 2 to 4 of the
[catalog export description](https://example.org/catalog-export) describe its file format.

## Decision

We will show the last known number of copies on the lending page, with the time it was read, when the catalog service
fails or is too slow. We will keep that number for a limited time that a setting controls.

### Terms

- **last known number**: the number of copies of a title that was most recently read from the catalog service.
- **stops the start**: the process exits before it serves a request.

### Rules

#### The lending page

- **R1** (`loans`). When the catalog service answers with a status from 500 to 599, or does not answer within 2 seconds,
  the lending page shows the last known number with the time it was read, as long as R2 keeps that number.

#### How long the number is kept

- **R2** (`loans`). A last known number is kept for the number of hours in `CATALOG_STALE_HOURS`, counted from the time
  it was read, and is not shown after that.
- **R3** (`loans`). Where `CATALOG_STALE_HOURS` is not set, its value is 6.
- **R4** (`loans`). A value of `CATALOG_STALE_HOURS` outside the range from 1 to 24 stops the start.

### Justification

The page stays useful while the catalog service fails, and the time beside the number shows how old it is (R1). The limit
on the hours keeps the page from showing a number of any age (R2, R4).

### Alternatives considered

No other option is recorded for this decision.

## Consequences

Negative:

- The lending page can show a number that is no longer correct, for up to 24 hours at the highest setting (R2, R4). In
  return, it still shows a number while the catalog service fails.
- When the catalog service does not answer, the page waits up to 2 seconds before it uses the last known number (R1). In
  return, a slower answer within that time still gives the reader a fresh number.
- A wrong value of `CATALOG_STALE_HOURS` keeps the whole service from starting (R4). In return, the mistake shows at the
  start, not during a failure of the catalog service.
````

### Message to the user

I wrote ADR-0009, "Show the last known number of copies when the catalog service fails", with the status `Accepted`. No other file changes. The Context links to sections 2 to 4 of the export description. I had no network access, so I have not read that page.

An accepted record is final once it merges, so please settle these questions before the merge:

1. What does the lending page show when the catalog service fails and there is no last known number, or the number is older than `CATALOG_STALE_HOURS`? The notes do not say, so no rule covers this case and the choice is left to whoever writes the code. If you want to fix it, for example as "number unavailable" or as an error, I will add a rule.
2. Do the hours count from the time the number was read? I wrote R2 that way because the page shows that time.
3. On what date did @example-manager accept the decision? The notes give none, so I used today's date, 2026-12-23.
4. Why was this chosen, and did the team consider other options? The notes give neither, so the reasons in the Justification and the trade-offs in the Consequences are my own inference. **Alternatives considered** says that no other option is recorded.
5. Does the lending page, together with its call to the catalog service, belong to `loans`? I tagged all four rules with that layer because the guide has no layer for the catalog.
6. Do your existing records have the headings **Owner** or **Participants and approvers**? I could not tell, so I left them out, and the record does not name @example-manager. If they do, should @example-manager go under both?
