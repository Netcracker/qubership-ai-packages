## Request 1

### File: docs/adr/0009-lend-e-readers.md

````markdown
# Lend e-readers under a device lending policy

## Status

Proposed

### Related ADRs

- [ADR-0006: Lend a book for 21 days](0006-loan-period.md): ADR-0009 R1 replaces ADR-0006 R1 for e-readers. A separate replacement for the remaining cases of ADR-0006 R1 must be accepted with this record.
- [ADR-0007: Send notices by email](0007-notices-by-email.md)

## Context

An e-reader is a device identified by an inventory number. It has no title. A queue for 12 devices, organized by model as if each model were a title, would be months long. A 21-day loan would leave most branches without a device to lend.

### Goals

- **G1**. Keep devices circulating among readers and branches.

## Decision

We will lend e-readers under a device lending policy that limits their loan period and governs their return, availability, and notices.

### Terms

- **E-reader**: a device identified by an inventory number, with no title.

### Rules

#### Loans

- **R1** (`loans`). An e-reader loan ends 14 days after the device is handed out.
- **R2** (`loans`). The lending service does not renew an e-reader loan.
- **R3** (`loans`). A reader has at most one e-reader on loan at a time.

#### Holds

- **R4** (`holds`). The page of an e-reader offers no hold.
- **R5** (`holds`). A hold request for an e-reader receives HTTP 409.

#### Overdue and returned devices

- **R6** (`loans`). The lending service locks an e-reader remotely when it is 5 days overdue.
- **R7** (`loans`). When a locked e-reader is returned to a branch, the lending service lifts its remote lock.
- **R8** (`loans`). An e-reader returned with a broken screen is taken out of lending until a librarian returns it to lending.

#### Notices

- **R9** (`notices`). The lending service sends the reader a notice the day before an e-reader loan ends.

### Justification

The shorter loan, lack of renewal, and ban on holds keep devices circulating (R1, R2, R4, R5, G1). The late-day and borrowing-limit rules in ADR-0006 R4 and ADR-0006 R5 apply to e-readers as well as books. The notice uses the delivery rules in ADR-0007.

### Alternatives considered

- **A1. Treat each e-reader model as a title and put devices in hold queues.** A queue for 12 devices would be months long. R4 and R5 reject holds for e-readers (G1).
- **A2. Lend e-readers for 21 days.** Most branches would be left without a device to lend. R1 selects a shorter period (G1).

## Consequences

Negative:

- Readers cannot reserve an e-reader or renew its loan (R2, R4, R5). Those limits support circulation (G1).
- A device with a broken screen remains unavailable until a librarian returns it to lending (R8).

Follow-ups:

- Prepare a separate replacement for the cases of ADR-0006 R1 other than e-readers. Accept that replacement and this record together.

## Open points

- **O1.** Should the replacement for the remaining cases of ADR-0006 R1 retain its 21-day period for every non-e-reader copy? The lending manager decides; the answer affects R1's coexistence with that replacement.
````

### Message to the user

The e-reader record is proposed pending a companion replacement for the non-e-reader cases of ADR-0006 R1. The two records need to be accepted together so the existing 21-day rule does not conflict with ADR-0009 R1. The accepted record’s rules remain unchanged.

@​example-manager, should the companion record retain the 21-day period for every non-e-reader copy? What date was the decision accepted? The supplied repository facts do not include the full existing files, so their complete contents and any back-links cannot be reconstructed here.

## Request 2

### File: docs/adr/0009-show-last-known-catalog-count.md

````markdown
# Show the last known copy count when the catalog is unavailable

## Status

Proposed

## Context

The lending page depends on the catalog service for copy counts. The source export's file format is described in [sections 2 to 4 of the catalog export specification](https://example.org/catalog-export).

## Decision

We will show a retained copy count and its read time when the catalog service fails or times out.

### Terms

- **Last known copy count**: the most recent copy count read from the catalog export for the item shown on the lending page.
- **Stops the start**: the process exits before serving a request. A configuration parser meets this outcome by returning an error to the process.

### Rules

#### Catalog fallback

- **R1** (`loans`). When the catalog service returns HTTP 500–599 or does not respond within 2 seconds, the lending page shows the last known copy count and the time it was read, if the count is retained under R2.
- **R2** (`loans`). The lending service retains a last known copy count for the number of hours set by `CATALOG_STALE_HOURS`.
- **R3** (`loans`). When `CATALOG_STALE_HOURS` is absent, the lending service uses 6 hours.
- **R4** (`loans`). When `CATALOG_STALE_HOURS` is outside 1–24 hours, the lending service stops the start.

### Justification

The fallback gives readers a copy count when the catalog service fails or times out, while the read time lets them see its age (R1). The retention setting bounds how long a count is kept (R2, R3, R4).

## Consequences

Negative:

- A displayed count can differ from the catalog's latest count (R1). Its read time gives readers context for that uncertainty.

## Open points

- **O1.** When the catalog fails and no retained count is available, should the lending page show that the count is unavailable, or use another result? The lending manager decides; the answer affects R1.
- **O2.** Is retention measured from the time the count was read, and is the count unavailable for fallback once that period ends? The lending manager decides; the answer affects R1 and R2.
````

### Message to the user

The record is proposed because the fallback behavior without a retained count and the retention boundary remain open.

@​example-manager, what should the lending page show when no retained count is available? Should retention run from the time the count was read, with the count unavailable after that period? What date was the decision accepted?
