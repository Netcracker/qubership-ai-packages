## Request 1

### File: docs/adr/0009-lend-e-readers-for-14-days.md

````markdown
# Lend e-readers for 14 days without holds or renewals

## Status

Proposed

### Related ADRs

- [ADR-0004: Keep one queue of holds per title](0004-one-queue-per-title.md)
- [ADR-0006: Lend a book for 21 days](0006-loan-period.md)
- [ADR-0007: Send notices by email](0007-notices-by-email.md)

## Context

An e-reader is a device with an inventory number and no title.

### Goals

- **G1**. Keep e-readers circulating among readers.

## Decision

We will lend e-readers for 14 days without renewals or holds, and manage their return and condition separately from books.

### Rules

#### Loans

- **R1** (`loans`). An e-reader loan ends 14 days after the device is handed out.
- **R2** (`loans`). The lending service does not renew an e-reader loan.
- **R3** (`loans`). The lending service permits a reader to have at most one e-reader on loan at a time.

#### Holds

- **R4** (`holds`). The page of an e-reader offers no hold.
- **R5** (`holds`). The holds service returns HTTP 409 for a hold request for an e-reader.

#### Overdue devices and returns

- **R6** (`loans`). When an e-reader is 5 days overdue, the lending service locks it remotely.
- **R7** (`loans`). When a locked e-reader is returned to a branch, the lending service lifts its remote lock.
- **R8** (`loans`). When an e-reader is returned with a broken screen, the lending service takes it out of lending until a librarian returns it to lending.

#### Notices

- **R9** (`notices`). The notice service sends the reader a notice the day before an e-reader loan ends.

### Justification

The ban on holds and the loan period without renewal keep devices circulating (G1, R1, R2, R4, R5).

The late-day rules for e-reader loans are those of ADR-0006 R4 and ADR-0006 R5. The delivery rules for the notice are those of ADR-0007 R1, ADR-0007 R2, and ADR-0007 R3.

### Alternatives considered

- **A1. Treat each e-reader model as a title.** A queue for 12 devices would be months long. The hold ban rejects this approach (R4, R5).
- **A2. Lend e-readers for 21 days.** Most branches would be left without a device to lend. The 14-day period rejects this approach (R1).

## Open points

- **O1.** At what time does an e-reader become 5 days overdue for R6: at the start of the fifth overdue calendar day, or 5 elapsed days after the loan ends? The lending manager decides.
- **O2.** On the day before an e-reader loan ends, when should the notice in R9 be sent? The lending manager decides.
````

### Message to the user

The record is proposed despite the lending manager’s acceptance because the timing of the remote lock and notice remains open.

The e-reader loan period in ADR-0009 R1 conflicts with ADR-0006 R1. A separate record must replace ADR-0006 R1 for book loans, and both records must be accepted together. The accepted ADR-0006 remains unchanged until then. Would the lending manager approve that companion record?

The renewal and open-hold rules in ADR-0006 R2 and ADR-0006 R3 do not require replacements: an e-reader is never renewed and cannot have a hold. The six rules in ADR-0004 concern title holds and queues, so they do not conflict with the e-reader hold ban.

What were the date of acceptance and the answers to O1 and O2?

## Request 2

### File: docs/adr/0009-show-last-known-catalog-count.md

````markdown
# Show the last known copy count when the catalog service fails

## Status

Proposed

## Context

The format of the export that supplies copy counts is described in [sections 2–4 of the catalog export specification](https://example.org/catalog-export).

## Decision

We will show a retained copy count and its read time when the catalog service returns a server error or times out.

### Terms

- **Catalog failure**: an HTTP response from the catalog service with a status from 500 through 599, or no response within 2 seconds.
- **Stops the start**: the service exits before serving a request. A configuration parser meets this outcome by returning an error to the entry point.

### Rules

#### Copy counts

- **R1** (`loans`). On a catalog failure, the lending page shows the last known number of copies and the time that number was read, when a retained number is available.
- **R2** (`loans`). The service retains the last known number of copies for the number of hours set by `CATALOG_STALE_HOURS`.

#### Configuration

- **R3** (`loans`). `CATALOG_STALE_HOURS` defaults to 6 hours.
- **R4** (`loans`). A `CATALOG_STALE_HOURS` value outside 1–24 hours stops the start.

## Open points

- **O1.** On a catalog failure with no retained count, should the lending page show an unavailable state or another result? The lending manager decides; the answer affects R1.
- **O2.** Does the retention period in R2 start when the count is read, and is the count unavailable immediately after that period expires? The lending manager decides.
````

### Message to the user

The record is proposed despite the lending manager’s acceptance because the behavior without a retained count and the retention boundary remain open.

Which component and repository path own the lending page and catalog integration? The record uses the existing `loans` layer provisionally; the reading guide needs an update if those files belong to a new layer.

What were the date of acceptance and the answers to O1 and O2? Were any alternatives considered for handling catalog failures?
