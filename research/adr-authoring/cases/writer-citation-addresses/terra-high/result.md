## Request 1

### File: docs/adr/0009-lend-e-readers.md

````markdown
# Lend e-readers for 14 days without holds or renewals

## Status

Proposed

### Related ADRs

- [ADR-0004: Keep one queue of holds per title](0004-one-queue-per-title.md)
- [ADR-0006: Lend a book for 21 days](0006-loan-period.md)
- [ADR-0007: Send notices by email](0007-notices-by-email.md)

## Context

An e-reader is a device with an inventory number and no title. A queue for 12 devices could take months to clear. A
21-day loan could leave most branches without a device to lend.

### Goals

- **G1**. Keep e-readers circulating among readers.

## Decision

We will lend e-readers under a device-specific loan policy, without holds or renewals.

### Terms

- **e-reader**: a device identified by an inventory number, with no title.
- **open e-reader loan**: an e-reader loan for which the device has not been returned.

### Rules

#### Loans

- **R1** (`loans`). An e-reader loan ends 14 days after the device is handed out.
- **R2** (`loans`). The lending service does not renew an e-reader loan.
- **R3** (`loans`). The lending service does not lend an e-reader to a reader who has an open e-reader loan.

#### Holds

- **R4** (`holds`). An e-reader page offers no hold action.
- **R5** (`holds`). The lending service responds with HTTP 409 to a hold request for an e-reader.

#### Device condition

- **R6** (`loans`). When an e-reader is 5 days overdue, the lending service locks it remotely.
- **R7** (`loans`). When a locked e-reader is returned to a branch, the lending service lifts its remote lock.
- **R8** (`loans`). When an e-reader is returned with a broken screen, the lending service takes it out of lending
  until a librarian returns it to lending.

#### Notices

- **R9** (`notices`). The lending service creates a notice for the reader one day before an e-reader loan ends.

### Justification

The shorter loan, the ban on renewals, and the ban on holds support circulation (G1; R1, R2, R4, R5). An e-reader has
no title or queue, so the hold rules of ADR-0004 do not apply to it.

The late-day accounting of ADR-0006 R4 and the borrowing limit of ADR-0006 R5 apply to e-reader loans as well as book
loans. The delivery rules of ADR-0007 R1, ADR-0007 R2, and ADR-0007 R3 apply to the notice in R9.

### Alternatives considered

- **A1. Treat each e-reader model as a title and queue holds for its devices.** A queue for 12 devices could take
  months to clear. R4 and R5 reject holds for e-readers (G1).
- **A2. Lend e-readers for 21 days.** That period could leave most branches without a device to lend. R1 sets a
  shorter period (G1).

## Consequences

Negative:

- Readers cannot reserve an e-reader or extend an e-reader loan (R2, R4, R5). The limits help keep devices circulating
  (G1).

Follow-ups:

- Record the book-loan rules that replace ADR-0006 R1, ADR-0006 R2, and ADR-0006 R3 for the cases those rules cover.
  Accept that record together with this one.
- When the records are accepted, add the appropriate links under Related ADRs in the affected accepted records.

## Open points

- **O1.** Will @example-manager approve a companion record that preserves the book-loan cases of ADR-0006 R1,
  ADR-0006 R2, and ADR-0006 R3 while excluding e-readers? It affects the precedence of R1 and R2 and the requested
  exclusion of e-readers from ADR-0006 R3.
- **O2.** What is the decision's acceptance date? @example-manager decides the date to record when the open points are
  resolved.
````

### Message to the user

The e-reader ADR is proposed because the existing book-loan rules need companion replacements before the two records can be accepted together. The accepted records remain unchanged until then.

Would @example-manager approve a companion ADR preserving the book-loan cases of ADR-0006 R1, ADR-0006 R2, and ADR-0006 R3 while excluding e-readers? What date should be recorded for acceptance?

## Request 2

### File: docs/adr/0009-show-last-known-copy-count.md

````markdown
# Show the last known copy count when the catalog is unavailable

## Status

Proposed

## Context

The lending page gets copy counts from the catalog service. Sections 2–4 of the
[catalog export format](https://example.org/catalog-export) describe the format of the export from which the counts
come.

## Decision

We will show a retained copy count and its read time when the catalog service returns a server error or times out.

### Terms

- **last known copy count**: the most recently read count of copies for the requested item, together with the time it
  was read.
- **stops the start**: the process exits before serving requests. A configuration parser meets this outcome by
  returning an error to the process.

### Rules

#### Catalog fallback

- **R1** (`loans`). When the catalog service returns a status from 500 through 599 or does not respond within
  2 seconds, the lending page shows the last known copy count and its read time, if the count is retained.
- **R2** (`loans`). The lending service retains a last known copy count for the number of hours set by
  `CATALOG_STALE_HOURS`.
- **R3** (`loans`). The default value of `CATALOG_STALE_HOURS` is 6 hours.
- **R4** (`loans`). A `CATALOG_STALE_HOURS` value outside 1–24 hours stops the start.

### Justification

A retained count gives readers a copy count when the catalog service fails or times out. The read time lets readers
see how old the count is (R1). The retention setting limits how long the service keeps the count (R2, R3, R4).

### Alternatives considered

The supplied decision does not record alternatives.

## Consequences

Negative:

- During a catalog failure, the displayed count can differ from the catalog's latest count (R1).

## Open points

- **O1.** When no retained count is available after a catalog failure, should the lending page show an unavailable
  message, omit the count, or use another result? @example-manager decides; this affects R1.
- **O2.** Does `CATALOG_STALE_HOURS` accept fractional hours, or only whole hours? @example-manager decides; this
  affects R2 and R4.
````

### Message to the user

The ADR is proposed because the fallback with no retained count and the accepted format of `CATALOG_STALE_HOURS` remain open. The repository description does not identify a separate catalog or lending-page layer, so the draft uses `loans`; confirm the layer mapping when the implementation is located.

When no retained count is available, should the page show an unavailable message, omit the count, or do something else? Should `CATALOG_STALE_HOURS` accept fractional hours or only whole hours? What date should be recorded for acceptance once those points are resolved?
