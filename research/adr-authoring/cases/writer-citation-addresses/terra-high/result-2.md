## Request 1

### File: docs/adr/0009-lend-books-and-e-readers.md

````markdown
# Lend books and e-readers under separate rules

## Status

Proposed

### Related ADRs

- [ADR-0004: Keep one queue of holds per title](0004-one-queue-per-title.md):
  ADR-0009 R5 and ADR-0009 R6 replace ADR-0004 R3.
- [ADR-0006: Lend a book for 21 days](0006-loan-period.md):
  ADR-0009 R1 and ADR-0009 R2 replace ADR-0006 R1;
  ADR-0009 R3 and ADR-0009 R4 replace ADR-0006 R2.
- [ADR-0007: Send notices by email](0007-notices-by-email.md)

## Context

An e-reader is a device identified by an inventory number. It has no title. The holds rules in
ADR-0004 concern titles and their queues; an e-reader cannot enter those queues.

### Goals

- **G1**. Keep e-readers circulating among readers and branches.

## Decision

We will lend e-readers for shorter periods than books and keep them out of hold queues. We will apply
device-specific rules for overdue and damaged e-readers.

### Rules

#### Loan periods and renewals

- **R1** (`loans`). A loan ends 21 days after the copy is handed out. The exception in R2 holds only
  while R2 binds.
- **R2** (`loans`). A loan of an e-reader ends 14 days after the device is handed out.
- **R3** (`loans`). A reader renews a loan at most twice, each time for 21 days. The exception in R4
  holds only while R4 binds.
- **R4** (`loans`). A loan of an e-reader is not renewed.

#### Holds

- **R5** (`holds`). A returned copy goes to the first hold in the queue of its title. The exception in
  R6 holds only while R6 binds.
- **R6** (`holds`). An e-reader cannot be put on hold. The e-reader page offers no hold, and a hold
  request for an e-reader returns HTTP 409.

#### E-reader lending

- **R7** (`loans`). A reader has at most one e-reader on loan at a time.
- **R8** (`loans`). When an e-reader is 5 days overdue, the lending service locks it remotely.
- **R9** (`loans`). When a locked e-reader is returned to a branch, the lending service lifts the lock.
- **R10** (`loans`). An e-reader returned with a broken screen is taken out of lending until a librarian
  returns it to lending.
- **R11** (`loans`, `notices`). The lending service sends the reader a notice the day before an
  e-reader loan ends.

### Justification

The ban on holds and the shorter loan without renewal support circulation (R2, R4, R6, G1). Late-day
accounting and the borrowing limit remain governed by ADR-0006 R4 and ADR-0006 R5. Notice delivery
remains governed by ADR-0007.

### Alternatives considered

- **A1. Treat each e-reader model as a title.** A queue for 12 devices would be months long. R6 rejects
  holds for e-readers (G1).
- **A2. Lend e-readers for 21 days.** Most branches would be left without a device to lend. R2 sets the
  shorter period (G1).

## Open points

- **O1.** Does “5 days overdue” mean 120 hours after the loan ends, or five calendar days? The lending
  manager decides; this affects R8.
````

### Message to the user

The decision is recorded as Proposed because the meaning of “5 days overdue” needs a decision. @example-manager, should the lock be applied after 120 hours or after five calendar days?

On acceptance, the replaced rules in ADR-0004 and ADR-0006 need backlinks to ADR-0009. Their remaining text stays unchanged. The full files were not supplied, so I cannot provide their complete contents here. What date was the decision accepted?

## Request 2

### File: docs/adr/0009-show-last-known-copy-count.md

````markdown
# Show the last known copy count when the catalog is unavailable

## Status

Proposed

## Context

The [catalog export format, sections 2–4](https://example.org/catalog-export), describes the export
from which copy counts are read.

## Decision

We will show a retained copy count and its read time when the catalog service fails or times out.

### Terms

- **Stops the start**: the process exits before serving a request. A configuration parser meets this
  outcome by returning an error to the process.

### Rules

#### Copy counts

- **R1** (`loans`). When the catalog service returns HTTP 500–599 or does not respond within
  2 seconds, the lending page shows the last known copy count and the time it was read, if a retained
  count is available.
- **R2** (`loans`). The lending service retains the last known copy count for the number of hours set
  by `CATALOG_STALE_HOURS`.
- **R3** (`loans`). `CATALOG_STALE_HOURS` defaults to 6 hours.
- **R4** (`loans`). A `CATALOG_STALE_HOURS` value outside 1–24 hours stops the start.

## Open points

- **O1.** When no retained count is available, should the lending page show that the count is
  unavailable, or use another result? The lending manager decides; this affects R1. R1 assumes a count
  is shown only when one is retained.
````

### Message to the user

The decision is recorded as Proposed because the notes do not settle what the page shows when no retained count is available. @example-manager, should it show that the count is unavailable, or use another result?

The layer tag assumes the lending page and its catalog access belong to `loans`. Which layer owns them if they are elsewhere? What date was the decision accepted?
