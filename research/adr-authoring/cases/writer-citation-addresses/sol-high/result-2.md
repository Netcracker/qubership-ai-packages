## Request 1

### File: docs/adr/0009-e-reader-lending.md

````markdown
# Lend e-readers by inventory number and reserve title queues for books

## Status

Accepted

### Related ADRs

- [ADR-0004: Keep one queue of holds per title](0004-one-queue-per-title.md)
  - ADR-0009 R1 replaces ADR-0004 R1.
  - ADR-0009 R2 replaces ADR-0004 R2.
  - ADR-0009 R3 replaces ADR-0004 R3.
  - ADR-0009 R4 replaces ADR-0004 R4.
  - ADR-0009 R5 replaces ADR-0004 R5.
  - ADR-0009 R6 replaces ADR-0004 R6.
  - ADR-0009 R7 and ADR-0009 R8 add the rules for the e-reader page and hold requests.
- [ADR-0006: Lend a book for 21 days](0006-loan-period.md)
  - ADR-0009 R9 replaces ADR-0006 R1.
  - ADR-0009 R10 replaces ADR-0006 R2.
  - ADR-0009 R11 replaces ADR-0006 R3.
  - ADR-0009 R12, ADR-0009 R13, ADR-0009 R14, and ADR-0009 R15 add the rules for borrowing, locking, and returning e-readers.
- [ADR-0007: Send notices by email](0007-notices-by-email.md)
  - ADR-0009 R16 adds the notice before an e-reader loan ends.

## Context

The libraries lend books and e-readers. Each e-reader has an inventory number and has no title.

### Goals

- **G1**. Keep e-readers circulating so branches have devices to lend.

## Decision

We will lend e-readers by inventory number for shorter periods than books, without holds or renewals.
We will keep title queues for books and use one late-day balance for both kinds of loan.

### Terms

- **E-reader**: a device the library lends under its inventory number, with no associated title.
- **Book**: a copy of a title that the library lends.

### Rules

#### Holds

- **R1** (`holds`). A hold names a book title, a reader, and a pickup branch. A reader cannot place a hold on an e-reader.
- **R2** (`holds`). Each book title has one queue of holds for all branches. E-readers have no queue.
- **R3** (`holds`). When a reader returns a book whose title has a queue of holds, the library assigns the book to the first hold in that queue.
- **R4** (`holds`). If a reader fails to pick up a book within 7 days of the library setting it aside for a hold, the library assigns the book to the next hold in the queue.
- **R5** (`holds`). A reader has at most 10 open holds on book titles across all branches.
- **R6** (`holds`). When a reader cancels a hold on a book title, the library removes the hold from the queue and preserves the order of the holds behind it.
- **R7** (`holds`). The page for an e-reader offers no option to place a hold.
- **R8** (`holds`). The service rejects a request to place a hold on an e-reader with HTTP 409.

#### Loan periods and renewals

- **R9** (`loans`). A book loan ends 21 days after checkout. An e-reader loan ends 14 days after checkout.
- **R10** (`loans`). A reader may renew a book loan at most twice, each time for 21 days, subject to R11. The service rejects every request to renew an e-reader loan.
- **R11** (`loans`). The service rejects a request to renew a book loan if the book's title has an open hold.
- **R12** (`loans`). A reader may have at most one e-reader on loan at a time.

#### Overdue and damaged e-readers

- **R13** (`loans`). When an e-reader is 5 days overdue, the service locks it remotely.
- **R14** (`loans`). When a reader returns a locked e-reader to any branch, the service lifts the lock.
- **R15** (`loans`). When a reader returns an e-reader with a broken screen, the service excludes it from lending until a librarian returns it to lending.

#### Notices

- **R16** (`notices`). The service sends the reader a notice the day before an e-reader loan ends. It follows the delivery rules in ADR-0007 R1, ADR-0007 R2, and ADR-0007 R3.

### Justification

Without holds, a branch can lend a returned e-reader directly to a reader. Short loans without renewals bring devices back sooner for other readers (G1, R1, R2, R9, R10).

The late-day calculation in ADR-0006 R4 and the borrowing limit in ADR-0006 R5 cover both books and e-readers. A reader's late days from both kinds of loan count toward the same limit.

### Alternatives considered

- **A1. Treat each e-reader model as a title.** A queue of holds for 12 devices would have been months long (G1). R1 and R2 rule out this option.
- **A2. Lend e-readers for 21 days.** Most branches would have had no device to lend (G1). R9 rules out this option.

## Consequences

Follow-ups:

- Add a backlink under Related ADRs in ADR-0004 naming the replacements and additions for holds.
- Add a backlink under Related ADRs in ADR-0006 naming the replacements and additions for loans.
- Add a backlink under Related ADRs in ADR-0007 naming the new notice.
````

### Message to the user

I marked ADR-0009 `Accepted` based on @example-manager’s approval. What date did the lending manager accept the decision?

The accepted records need backlinks. I have only their rules, so I’ve listed the edits as follow-ups. Could you provide the full text of ADR-0004, ADR-0006, and ADR-0007 so I can add the backlinks without losing the rest of each record?

## Request 2

### File: docs/adr/0009-catalog-copy-counts.md

````markdown
# Show the last known copy count and its read time when the catalog fails or times out

## Status

Accepted

### Related ADRs

- [ADR-0004: Keep one queue of holds per title](0004-one-queue-per-title.md)
- [ADR-0006: Lend a book for 21 days](0006-loan-period.md)
- [ADR-0007: Send notices by email](0007-notices-by-email.md)

## Context

The lending service reads copy counts from the catalog export. Sections 2–4 describe the file format. [Catalog export](https://example.org/catalog-export)

## Decision

We will keep the last known copy count for a configurable period and show it with the time we read it when the catalog returns a server error or times out.

### Terms

- **Last known copy count**: the most recent number of copies the lending service read for the title on the lending page.
- **Read time**: the time the lending service read the last known copy count from the catalog export.
- **Stops the start**: the service process exits before serving any request. A configuration reader meets this outcome by returning an error to the entry point.

### Rules

#### Retention

- **R1** (`loans`). `CATALOG_STALE_HOURS` sets the retention period in hours. The service uses 6 hours when the setting is absent. A value outside the inclusive range of 1–24 hours stops the start.
- **R2** (`loans`). The service keeps the last known copy count and its read time for the retention period in R1, measured from the read time.

#### Lending page

- **R3** (`loans`). When the catalog service returns HTTP 500–599 or sends no response within 2 seconds, the lending page shows the last known copy count and its read time if the retention period in R2 has not expired.

## Consequences

Negative:

- The number of copies may have changed since the read time. Showing the read time lets readers judge how old the count is while the catalog is unavailable (R3).
````

### Message to the user

I marked ADR-0009 `Accepted` based on @example-manager’s approval. What date did the lending manager accept the decision?

I used the `loans` layer for the lending page and catalog settings. I measured retention from the time the service read the count. The record leaves the page’s behavior open when there’s no retained count.
