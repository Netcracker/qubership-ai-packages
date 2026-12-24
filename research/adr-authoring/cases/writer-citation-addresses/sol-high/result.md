## Request 1

### File: docs/adr/0009-lend-e-readers.md

````markdown
# Lend e-readers for 14 days without holds or renewals

## Status

Accepted

### Participants and approvers

The lending manager, @example-manager, approved the e-reader lending policy.

### Related ADRs

- [ADR-0004: Keep one queue of holds per title](0004-one-queue-per-title.md)
  - ADR-0009 R1 replaces ADR-0004 R1.
  - ADR-0009 R2 replaces ADR-0004 R2.
  - ADR-0009 R3 replaces ADR-0004 R3.
  - ADR-0009 R4 replaces ADR-0004 R4.
  - ADR-0009 R5 replaces ADR-0004 R5.
  - ADR-0009 R6 replaces ADR-0004 R6.
  - ADR-0009 R7 and ADR-0009 R8 add the rules for hold requests on e-readers.
- [ADR-0006: Lend a book for 21 days](0006-loan-period.md)
  - ADR-0009 R9 replaces ADR-0006 R1.
  - ADR-0009 R10 replaces ADR-0006 R2.
  - ADR-0009 R11 replaces ADR-0006 R3.
  - ADR-0009 R12, ADR-0009 R13, ADR-0009 R14, ADR-0009 R15, and ADR-0009 R16 add rules for e-reader loans.
- [ADR-0007: Send notices by email](0007-notices-by-email.md)

## Context

The libraries lend books and e-readers. Each e-reader has an inventory number and no title. A queue of holds for a
title therefore has no place for an e-reader.

### Goals

- **G1**. Keep e-readers circulating so branches have devices to lend.

## Decision

We will lend e-readers for 14 days without holds or renewals, limit each reader to one device, and count late days
across books and e-readers. We will notify readers before the loan ends, lock overdue devices remotely, and keep
devices with broken screens out of lending until a librarian restores them.

### Terms

- **E-reader**: a device that the library identifies by its inventory number and that has no title.
- **Copy**: a physical copy of a book with a title.

### Rules

#### Holds on books

- **R1** (`holds`). A hold on a book names a title, a reader, and a pickup branch.
- **R2** (`holds`). Each book title has one queue of holds for all branches.
- **R3** (`holds`). When a reader returns a copy, the library assigns it to the first hold in the queue for its title.
- **R4** (`holds`). If the reader does not pick up a copy set aside for a hold within 7 days, the library assigns the
  copy to the next hold in the queue for its title.
- **R5** (`holds`). A reader has at most 10 open holds on books.
- **R6** (`holds`). When a reader cancels a hold on a book, the library removes it from the queue and preserves the
  order of the holds behind it.

#### Holds on e-readers

- **R7** (`holds`). The page for an e-reader offers no way to place a hold on it.
- **R8** (`holds`). The service rejects every request to place a hold on an e-reader with HTTP 409.

#### Loan periods and renewals

- **R9** (`loans`). A book loan ends 21 days after the library hands the copy to the reader. An e-reader loan ends
  14 days after the library hands the device to the reader.
- **R10** (`loans`). A reader may renew a book loan at most twice, each time for 21 days, subject to R11. The service
  rejects every request to renew an e-reader loan.
- **R11** (`loans`). The service rejects a request to renew a book loan when the title has an open hold.

#### E-reader loans and returns

- **R12** (`loans`). The service allows a reader to have at most one e-reader on loan at a time.
- **R13** (`loans`). When an e-reader reaches 5 days overdue, the service locks it remotely.
- **R14** (`loans`). When a reader returns a locked e-reader to a branch, the service lifts the lock.
- **R15** (`loans`). When a reader returns an e-reader with a broken screen, the library takes it out of lending
  until a librarian returns it to lending.
- **R16** (`loans`). The service counts late days from e-reader loans and book loans together on the reader's account
  when applying the borrowing limit in ADR-0006 R5. It calculates late days for e-readers under ADR-0006 R4.

#### Notices

- **R17** (`notices`). The service sends the reader a notice the day before an e-reader loan ends. The notice follows
  the delivery rules in ADR-0007 R1, ADR-0007 R2, and ADR-0007 R3.

### Justification

Without holds, a branch can lend a returned e-reader to a reader who is there to pick it up (R7, R8). The shorter
loan and the ban on renewals give other readers a chance to borrow the device sooner (R9, R10). Both choices serve G1.

### Alternatives considered

- **A1. Treat each e-reader model as a title.** A model would have its own queue of holds. The team expected readers
  to wait months in a queue for 12 devices (G1). R7 and R8 rule out this option.
- **A2. Lend e-readers for 21 days.** The team expected most branches to have no device to lend under this option
  (G1). R9 rules it out.
````

### Message to the user

What date did @example-manager accept ADR-0009? I’ve recorded the decision as `Accepted` and left the date blank.

I have only the rules from ADR-0004 and ADR-0006. Please share both full files so I can add the required reciprocal links under **Related ADRs** and preserve the rest of each record. Both records retain `Accepted` status.

I used `holds` for the e-reader page and hold requests, and `loans` for device locks and lending eligibility. Please confirm those layers against the code.

## Request 2

### File: docs/adr/0009-show-last-known-copy-count.md

````markdown
# Show the last known copy count when the catalog fails or times out

## Status

Accepted

### Participants and approvers

The lending manager, @example-manager, approved the policy for displaying copy counts during catalog failures.

## Context

The lending page gets copy counts from the catalog service. Sections 2–4 of the
[catalog export specification](https://example.org/catalog-export) describe the file format of the export that
supplies those counts.

## Decision

We will show the last known copy count and the time we read it when the catalog returns a server error or times out.
We will limit how long the service keeps the count.

### Terms

- **Last known copy count**: the most recent count the lending service successfully read for the item on the lending
  page, while the service still retains that count under R1.
- **Stops the start**: the lending service exits before serving any request. A configuration parser meets this
  requirement by returning an error that prevents startup.

### Rules

#### Retention

- **R1** (`loans`). The lending service keeps the last known copy count and its read time for the number of hours
  specified by `CATALOG_STALE_HOURS`, measured from the time it read the count. The setting defaults to 6 hours.
  A value outside the range of 1–24 hours inclusive stops the start.

#### Display

- **R2** (`loans`). If the catalog service returns HTTP 500–599 or sends no response within 2 seconds of the request,
  the lending page shows the last known copy count, if available, alongside the time the lending service read it.
````

### Message to the user

What date did @example-manager accept ADR-0009? I’ve recorded the decision as `Accepted` and left the date blank.

I used `loans` for the lending page, catalog lookup, and startup check. I also measured retention from the time the service read the count. The record leaves the page’s behavior open when no retained count is available.
