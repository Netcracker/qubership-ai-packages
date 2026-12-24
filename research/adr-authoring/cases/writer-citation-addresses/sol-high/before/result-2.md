## Request 1

### File: docs/adr/0009-lending-books-and-e-readers.md

````markdown
# Apply separate lending policies to books and e-readers

## Status

Accepted

### Date

2026-12-23

### Related ADRs

- [ADR-0004: Keep one queue of holds per title](0004-one-queue-per-title.md)
- [ADR-0006: Lend a book for 21 days](0006-loan-period.md). R1 and R2 are replaced by R4 and R5 of this record,
  respectively. R9 extends the late-day accounting of ADR-0006 R4 to e-readers.

## Context

The libraries lend both books and e-readers. Branches have a limited supply of e-readers.

### Goals

- **G1**. Keep e-readers circulating so that branches have devices available to lend.

## Decision

We will distinguish books from e-readers in the lending policy. E-readers will have their own rules for identification,
holds, loan periods, renewals, lending limits, returns, and reminders.

### Terms

- **e-reader**: a physical electronic reading device in the library's inventory.

### Rules

#### Identification and holds

- **R1** (`loans`, `holds`). The service identifies an e-reader by its inventory number and associates it with no title.
- **R2** (`holds`). The page of an e-reader offers no hold action.
- **R3** (`holds`). The service rejects every request to place a hold on an e-reader with HTTP 409.

#### Loan periods and renewals

- **R4** (`loans`). A book loan ends 21 days after the copy is handed out. An e-reader loan ends 14 days after the
  device is handed out.
- **R5** (`loans`). A reader renews a book loan at most twice, each time for 21 days. The service refuses every
  request to renew an e-reader loan.
- **R6** (`loans`). The service refuses to lend an e-reader to a reader who already has an open e-reader loan.

#### Overdue and damaged devices

- **R7** (`loans`). When an open e-reader loan reaches 5 days overdue, the service locks the device remotely.
  The service lifts the lock when the device is returned to a branch.
- **R8** (`loans`). An e-reader returned with a broken screen becomes unavailable for lending until a librarian
  restores it to lending.
- **R9** (`loans`). The service calculates late days for a returned e-reader using the calculation of ADR-0006 R4
  and adds them to the same reader account total as late days from book loans.

#### Notices

- **R10** (`notices`). The service issues a notice to the reader one day before an e-reader loan ends.

### Justification

The ban on holds (R2, R3), shorter loan period (R4), and prohibition on renewals (R5) help keep devices available
for lending (G1).

A shared late-day total (R9) lets the borrowing eligibility rule of ADR-0006 R5 account for overdue loans of
both kinds.

### Alternatives considered

- **A1. Represent each e-reader model as a title.** Rejected by R1–R3. This would place devices in the queues
  governed by ADR-0004 R2. A queue for just 12 devices would be months long (G1).
- **A2. Lend e-readers for 21 days.** Rejected by R4. The team concluded that most branches would be left without
  a device to lend (G1).

## Consequences

Negative:

- Readers who need an e-reader for longer periods may have to interrupt their reading in exchange for greater
  availability across branches (R4, R5, G1).
- Overdue e-readers require remote lock management, and damaged devices require librarian intervention before
  they can return to circulation (R7, R8).
````

### File: docs/adr/0006-loan-period.md

````markdown
# Lend a book for 21 days

## Status

Accepted

<!-- Existing acceptance date and other metadata. -->

### Related ADRs

- [ADR-0009: Apply separate lending policies to books and e-readers](0009-lending-books-and-e-readers.md).
  ADR-0009 R4 replaces R1, ADR-0009 R5 replaces R2, and ADR-0009 R9 extends the late-day accounting of R4 to
  e-readers.

<!-- Existing Context, Decision, and other sections preceding Rules. -->

### Rules

- **R1** (`loans`). A loan ends 21 days after the copy is handed out.
- **R2** (`loans`). A reader renews a loan at most twice, each time for 21 days.
- **R3** (`loans`). A loan of a title with an open hold is not renewed.
- **R4** (`loans`). A copy returned after its loan ended adds a late day to the reader's account for each day.
- **R5** (`loans`). A reader with 30 late days or more borrows nothing until a librarian clears the account.

<!-- Existing sections following Rules. -->
````

### Message to the user

ADR-0009 records the lending policy accepted by @example-manager. I used December 23, 2026, as the acceptance date.

The replacement rules preserve the existing loan period and renewal limit for books. ADR-0004 and ADR-0006 R3 concern title-based holds, which are outside the scope of e-reader lending. ADR-0006 R4 supplies the late-day calculation, ADR-0006 R5 governs borrowing eligibility, and ADR-0007 governs notice delivery.

ADR-0006 needs a reciprocal link under **Related ADRs**. Its original metadata and sections beyond the supplied rules are represented by placeholders in the draft.

## Request 2

### File: docs/adr/0009-display-last-known-copy-count.md

````markdown
# Display the last known number of copies when the catalog service fails

## Status

Proposed

## Context

The lending page depends on the catalog service for the number of copies.

The [catalog export specification](https://example.org/catalog-export) describes the format of the export
in sections 2–4.

## Decision

We will retain the last known number of copies for a configurable period and display it with its read time
when the catalog service fails.

### Terms

- **Last known number of copies**: the number of copies from the most recent successful reading for the requested title.
- **Stops the start**: the service process exits before serving a request. A component that reads the configuration
  satisfies this outcome by returning an error to the startup code.

### Rules

- **R1** (`loans`). When the catalog service returns an HTTP status in the range 500–599 or fails to respond within
  2 seconds, the lending page displays the last known number of copies and the time it was read if the number is
  still retained under R2. If no retained number exists under either failure condition, the page displays that
  the number of copies is unavailable.
- **R2** (`loans`). The service retains the last known number of copies and its read time for
  `CATALOG_STALE_HOURS` hours from the time it was read.
- **R3** (`loans`). The setting `CATALOG_STALE_HOURS` accepts values from 1 to 24 hours inclusive and defaults to
  6 hours when absent. A value outside this range stops the start.

### Justification

Using the last known number of copies keeps availability information accessible during a catalog service failure.
Displaying the read time lets the reader assess the age of that information (R1).

The retention period limits the age of the number of copies that the lending page can display (R2, R3).

### Alternatives considered

None recorded.

## Consequences

Negative:

- The displayed number of copies may differ from the number actually available at the time of the request (R1).

## Open points

- **O1.** Should the lending page display that the number of copies is unavailable when the catalog service fails
  and the last known number has expired or has never been read, or should it display an error page? R1 assumes
  the former. @example-manager decides.
````

### Message to the user

The ADR captures the agreed fallback behavior, retention period, configuration limits, and catalog export reference.

It remains `Proposed` pending one clarification. When the catalog service fails and there is no retained number of copies, should the lending page display that the number is unavailable or show an error page?
