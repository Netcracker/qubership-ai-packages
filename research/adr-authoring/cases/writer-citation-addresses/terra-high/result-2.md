## Request 1

### File: docs/adr/0009-lend-e-readers.md

````markdown
# Lend e-readers under device-specific rules

## Status

Proposed

### Related ADRs

- [ADR-0004: Keep one queue of holds per title](0004-one-queue-per-title.md): ADR-0009 R3 replaces ADR-0004 R1, ADR-0004 R2, ADR-0004 R3, ADR-0004 R4, ADR-0004 R5, and ADR-0004 R6 for e-readers. Replacement rules for the other cases need a separate record.
- [ADR-0006: Lend a book for 21 days](0006-loan-period.md): ADR-0009 R1 and ADR-0009 R2 replace ADR-0006 R1, ADR-0006 R2, and ADR-0006 R3 for e-readers. Replacement rules for the other cases need a separate record.
- [ADR-0007: Send notices by email](0007-notices-by-email.md)

## Context

The libraries lend e-readers as well as books. An e-reader has an inventory number and has no title. A queue for 12 e-readers would be months long. A 21-day loan would leave most branches without a device to lend.

### Goals

- **G1**. Keep e-readers circulating among readers.

## Decision

We will lend e-readers under device-specific loan, availability, and return rules.

### Terms

- **E-reader**: a device identified by an inventory number and without a title.

### Rules

#### Loans

- **R1** (`loans`). An e-reader loan ends 14 days after the device is handed out.
- **R2** (`loans`). The lending service does not renew an e-reader loan.
- **R3** (`holds`). The e-reader page offers no hold, and the lending service returns HTTP 409 for a hold request for an e-reader.
- **R4** (`loans`). The lending service permits a reader to have at most one e-reader on loan at a time.
- **R5** (`loans`). An e-reader loan's late days count alongside book loans' late days toward the borrowing limit in ADR-0006 R5.

#### Device returns

- **R6** (`loans`). When an e-reader is 5 days overdue, the lending service locks it remotely.
- **R7** (`loans`). When a locked e-reader is returned to a branch, the lending service lifts its remote lock.
- **R8** (`loans`). When an e-reader is returned with a broken screen, the lending service takes it out of lending until a librarian returns it to lending.

#### Notices

- **R9** (`loans`, `notices`). The lending service sends the reader a notice the day before an e-reader loan ends.

### Justification

The shorter loan, no renewals, and no holds keep devices circulating (R1, R2, R3; G1). The limit per reader also supports circulation (R4, G1). Late days contribute to the reader's existing account limit (R5). The remote lock and return rules address overdue and damaged devices (R6, R7, R8).

The late-day calculation for an overdue e-reader follows ADR-0006 R4. The notice uses the delivery rules in ADR-0007 R1, ADR-0007 R2, and ADR-0007 R3 (R9).

### Alternatives considered

- **A1. Treat each e-reader model as a title and queue holds for it.** A queue for 12 devices would be months long. R3 excludes holds for e-readers (G1).
- **A2. Lend e-readers for 21 days.** Most branches would be left without a device to lend. R1 sets a shorter period (G1).

## Consequences

Negative:

- Readers cannot reserve an e-reader or renew its loan. The limits support circulation (R2, R3; G1).
- A broken screen removes a device from lending until a librarian returns it to lending (R8).

Follow-ups:

- Add replacement rules for the cases of ADR-0004 R1, ADR-0004 R2, ADR-0004 R3, ADR-0004 R4, ADR-0004 R5, and ADR-0004 R6 that do not concern e-readers.
- Add replacement rules for the cases of ADR-0006 R1, ADR-0006 R2, and ADR-0006 R3 that do not concern e-readers.
- When this record and the replacement record are accepted, add the corresponding links under Related ADRs in ADR-0004 and ADR-0006.

## Open points

- **O1.** Should @example-manager preserve the existing rules for non-e-reader holds and loans in a separate replacement record? The alternatives are to preserve those cases or decide different rules for them. The answer affects R1, R2, and R3 and the replacement of the earlier rules.
````

### Message to the user

The lending manager has accepted the device decision, but the record is **Proposed** until the replacement rules for the other cases are settled. The existing accepted records remain in force in the meantime.

Should the separate replacement record preserve the current rules for non-e-reader holds and loans? It and ADR-0009 need to be accepted together. What was the decision’s acceptance date?

## Request 2

### File: docs/adr/0009-show-last-known-copy-count.md

````markdown
# Show the last known copy count when the catalog is unavailable

## Status

Proposed

## Context

The lending page depends on the catalog service for copy counts. Sections 2–4 of the [catalog export format](https://example.org/catalog-export) describe the format from which the counts come.

## Decision

We will show a retained copy count and its read time when the catalog service returns a server error or does not respond within the timeout.

### Terms

- **Last known copy count**: the most recently read number of copies for the item shown on the lending page, together with the time it was read.
- **Stops the start**: the service exits before serving a request. A configuration parser meets this outcome by returning an error to the entry point.

### Rules

#### Catalog fallback

- **R1** (`loans`). When the catalog service returns HTTP 500–599 or does not respond within 2 seconds, the lending page shows the retained last known copy count and its read time.
- **R2** (`loans`). The lending service retains a last known copy count for the number of hours set by `CATALOG_STALE_HOURS`.

#### Configuration

- **R3** (`loans`). `CATALOG_STALE_HOURS` defaults to 6 hours when it is unset.
- **R4** (`loans`). A `CATALOG_STALE_HOURS` value outside 1–24 hours stops the start.

### Justification

The fallback gives readers a copy count when the catalog service fails or is too slow (R1). Its read time lets readers judge the age of the count, and retention limits that age (R1, R2). The setting allows the retention period to be adjusted within a bounded range (R3, R4).

### Alternatives considered

No alternatives were recorded in the supplied notes.

## Consequences

Negative:

- A retained count can differ from the catalog's latest count. Showing its read time gives readers context for that uncertainty (R1).

## Open points

- **O1.** When no last known copy count is available, including after its retention period ends, should @example-manager have the page show an unavailable state or another result? R1 assumes a retained count is available.
- **O2.** Should @example-manager allow fractional values of `CATALOG_STALE_HOURS`, or only whole hours? R2 and R4 allow either reading.
````

### Message to the user

The record is **Proposed** because two details remain open:

- When no retained count is available, should the lending page show an unavailable state or another result?
- Should `CATALOG_STALE_HOURS` accept fractional hours or only whole hours?

What was the decision’s acceptance date?
