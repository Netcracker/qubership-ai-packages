## Request 1

### File: docs/adr/0009-lend-e-readers.md

````markdown
# Lend e-readers under a separate lending policy

## Status

Proposed

### Related ADRs

- [ADR-0006: Lend a book for 21 days](0006-loan-period.md): ADR-0009 R10 extends the late-day calculation of ADR-0006 R4 to e-readers. ADR-0009 R11 adds the combined late-day total for the borrowing limit of ADR-0006 R5.

## Context

The libraries lend books and e-readers. E-readers are individual devices that the libraries track in their inventory.

### Goals

- **G1**. Keep e-readers circulating so branches have devices available to lend.

## Decision

We will lend e-readers under a lending policy specific to devices.

### Terms

- **e-reader**: a device for reading electronic books in the library's lending inventory.

### Rules

#### Loans

- **R1** (`loans`). The lending service identifies each e-reader by its inventory number, without associating it with a title.
- **R2** (`loans`). An e-reader loan ends 14 days after the device is handed out.
- **R3** (`loans`). The lending service rejects every request to renew an e-reader loan.
- **R4** (`loans`). A reader has at most one open e-reader loan.

#### Holds

- **R5** (`holds`). The page of an e-reader omits the action to place a hold.
- **R6** (`holds`). The service rejects every request to place a hold on an e-reader with HTTP 409.

#### Device condition

- **R7** (`loans`). When an e-reader loan becomes 5 days overdue, the service remotely locks the device.
- **R8** (`loans`). When a locked e-reader is returned to a branch, the service lifts the remote lock.
- **R9** (`loans`). An e-reader returned with a broken screen stays out of lending until a librarian returns it to lending.

#### Late days

- **R10** (`loans`). For an e-reader returned after its loan ends, the service adds late days to the reader's account using the calculation of ADR-0006 R4.
- **R11** (`loans`). The reader's late-day total for the borrowing limit of ADR-0006 R5 includes late days from both book loans and e-reader loans.

#### Notices

- **R12** (`notices`). The service generates a notice for the reader one day before the e-reader loan ends.

### Justification

Short loans without renewals (R2, R3) and lending without holds (R5, R6) help keep devices available to successive readers (G1).

A shared late-day total prevents readers from accumulating separate balances toward the borrowing limit (R10, R11).

### Alternatives considered

- **A1. Treat each e-reader model as a title and place holds on it.** A queue for 12 devices would leave readers waiting months (G1). R1, R5, and R6 rule out this design.
- **A2. Lend e-readers for 21 days.** Most branches would run out of devices to lend (G1). R2 rules out this loan period.

## Consequences

Negative:

- A reader who needs an e-reader for longer than one loan must arrange another loan and may find that every device is unavailable (R2, R3, R5, R6).

## Open points

- **O1.** Will the lending manager, @example-manager, approve a companion ADR replacing ADR-0006 R1 with a rule that explicitly governs book loans? The companion ADR and this record need to be accepted together to resolve the conflict with ADR-0009 R2.
````

### Message to the user

I propose a companion ADR entitled “Lend a book for 21 days” to replace ADR-0006 R1 with the following rule:

> A book loan ends 21 days after the copy is handed out.

ADR-0006 R1 defines the loan period without an explicit restriction to books, which conflicts with ADR-0009 R2. The ADR-authoring skill requires both records to be accepted together. ADR-0009 therefore has `Proposed` status pending resolution of ADR-0009 O1.

ADR-0006 R2 permits zero renewals, and ADR-0006 R3 concerns loans of titles with open holds. Neither requires replacement. The hold rules in ADR-0004 concern titles and holds, and the notice delivery rules in ADR-0007 already govern the new notice.

Do you approve the companion ADR preserving the book loan period?

## Request 2

### File: docs/adr/0009-show-last-known-copy-count.md

````markdown
# Show the last known number of copies during catalog service failures

## Status

Accepted

### Date

2026-12-23

## Context

The lending page uses numbers of copies from the catalog service. Sections 2–4 of the [catalog export specification](https://example.org/catalog-export) describe the format of the export that supplies these numbers.

## Decision

We will show retained copy counts when the catalog service returns a server error or times out.

### Terms

- **last known number of copies**: the most recently read number of copies for a catalog entry.
- **stops the start**: the service process exits before serving a request. A configuration parser meets this requirement by returning an error that prevents startup.

### Rules

#### Retention

- **R1** (`loans`). The setting `CATALOG_STALE_HOURS` specifies the retention period in hours and defaults to 6. A value outside the inclusive range of 1–24 hours stops the start.
- **R2** (`loans`). The lending service retains the last known number of copies and its read time for the duration specified by `CATALOG_STALE_HOURS`, measured from the time the number was read.

#### Display

- **R3** (`loans`). When a number of copies is retained under R2, the lending page displays the last known number of copies and its read time if the catalog service returns HTTP 500–599 or fails to respond within 2 seconds.

### Justification

Displaying the retained number gives readers information about the available copies during a catalog service failure. The read time lets readers judge the age of that information (R3).

The retention period limits the age of information the lending page can display during a failure (R1, R2).

### Alternatives considered

No rejected alternatives were recorded.

## Consequences

Negative:

- Readers may see a number that differs from the actual number of available copies if the catalog changes after the last read (R3).
````

### Message to the user

ADR-0009 records the decision as `Accepted`, with the approval of @example-manager and December 23, 2026, as the assumed acceptance date.

The fallback applies while a previously read count is available within its retention period. The page behavior when no retained count is available is an implementation choice.
