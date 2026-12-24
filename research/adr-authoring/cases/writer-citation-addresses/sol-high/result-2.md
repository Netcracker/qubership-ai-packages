## Request 1

### File: docs/adr/0009-lend-e-readers.md

````markdown
# Lend e-readers for 14 days without renewals or holds

## Status

Accepted

### Date

2026-12-24

### Related ADRs

- [ADR-0004: Keep one queue of holds per title](0004-one-queue-per-title.md)
- [ADR-0006: Lend a book for 21 days](0006-loan-period.md)
- [ADR-0007: Send notices by email](0007-notices-by-email.md)

## Context

The library lends books and e-readers. An e-reader has an inventory number and no title, so it has no queue of holds
under ADR-0004. The book loan period and renewal rules in ADR-0006 R1, ADR-0006 R2, and ADR-0006 R3 cover books only.

### Goals

- **G1**. Keep e-readers circulating so branches have devices to lend.

## Decision

We will lend e-readers for 14 days without renewals or holds. We will limit how many devices a reader can borrow at
once, send a notice before each loan ends, and manage overdue and damaged devices separately.

### Terms

- **E-reader**: a device the library identifies by its inventory number.
- **Open e-reader loan**: a loan from the time the library hands out the e-reader until a branch receives it back,
  including any time the loan is overdue.

### Rules

#### Loans and renewals

- **R1** (`loans`). An e-reader loan ends 14 days after the library hands out the device.
- **R2** (`loans`). The lending service rejects every request to renew an e-reader loan.
- **R3** (`loans`). The lending service rejects an e-reader loan if the reader already has an open e-reader loan.
- **R4** (`loans`). The lending service counts late days from e-reader loans under ADR-0006 R4 in the same account
  total as late days from book loans. It uses that combined total for the borrowing limit in ADR-0006 R5.

#### Holds

- **R5** (`holds`). The e-reader page offers no way to place a hold on the device.
- **R6** (`holds`). The lending service rejects every hold request for an e-reader with HTTP 409.

#### Notices

- **R7** (`notices`). The lending service sends the reader a notice the day before an e-reader loan ends. It uses
  ADR-0007 R1 for delivery, ADR-0007 R2 for retries, and ADR-0007 R3 for readers without an email address.

#### Overdue and damaged devices

- **R8** (`loans`). The lending service remotely locks an e-reader when its open loan reaches 5 days overdue.
- **R9** (`loans`). The lending service lifts the overdue lock when a branch receives the e-reader back.
- **R10** (`loans`). When a reader returns an e-reader with a broken screen, the lending service takes it out of
  lending until a librarian returns it to lending.

### Justification

A shorter loan gives the next reader an earlier chance to borrow the device. Rejecting renewals keeps the current
reader from extending that loan (R1, R2, G1). Without holds, a branch can lend a returned device as soon as it is
available (R5, R6, G1).

### Alternatives considered

- **A1. Treat each e-reader model as a title.** This would put e-readers in the queues of holds. The team expected
  readers to wait months in a queue for 12 devices (R5, R6, G1).
- **A2. Lend e-readers for 21 days.** The team expected most branches to run out of devices to lend (R1, G1).
````

### Message to the user

I used December 24, 2026, as the date @example-manager accepted ADR-0009. What date should I use if the decision was accepted earlier?

I treated the existing holds and book loan rules as limited to their stated scope. ADR-0009 applies the existing late-day and notice rules to e-readers, so the accepted records need no replacements or backlinks.

## Request 2

### File: docs/adr/0009-show-last-known-copy-count.md

````markdown
# Show the last known copy count when the catalog returns a server error or times out

## Status

Accepted

### Date

2026-12-24

## Context

The catalog service supplies copy counts from an export. [Sections 2–4 of the catalog export specification](https://example.org/catalog-export)
describe the file format.

## Decision

We will show the last known copy count and the time it was read when the catalog service returns a server error or
times out. We will limit how long the lending service keeps each count.

### Terms

- **Last known copy count**: the most recent count the lending service read for the item on the lending page.
- **Stops the start**: the lending service exits before serving any request. A configuration parser stops the start
  by returning an error to the service entry point.

### Rules

#### Retention

- **R1** (`loans`). The lending service uses `CATALOG_STALE_HOURS` as the number of hours to keep a copy count.
  If the setting is absent, the service uses 6 hours. A value outside the inclusive range of 1–24 hours stops the start.
- **R2** (`loans`). The lending service keeps the last known copy count and the time it was read until
  `CATALOG_STALE_HOURS` hours have elapsed since the read.

#### Lending page

- **R3** (`loans`). If the catalog service returns HTTP 500–599 or sends no response within 2 seconds of the request,
  the lending page shows the last known copy count and the time it was read, provided the service still retains the
  count under R2.
````

### Message to the user

I used December 24, 2026, as the date @example-manager accepted ADR-0009. What date should I use if the decision was accepted earlier?

I used `loans` for the lending page, catalog lookup, and retention setting. I measured retention from the time the service read the count. The record leaves the page’s behavior open when no count is available or the count has expired.
