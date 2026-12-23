## Request 1

### File: docs/adr/0009-lend-e-readers.md

````markdown
# Lend e-readers without holds or renewals

## Status

Proposed

### Related ADRs

- [ADR-0006: Lend a book for 21 days](0006-loan-period.md): ADR-0009 R1 and a companion rule for book loans must together replace ADR-0006 R1.

## Context

An e-reader is a device identified by an inventory number. It has no title. The lending manager, @example-manager, accepted the decision to lend e-readers under the rules in this record.

### Goals

- **G1**. Keep e-readers circulating among readers.

## Decision

We will lend e-readers for a shorter period than books, without holds or renewals, and manage their return and condition as devices.

### Rules

#### Loans

- **R1** (`loans`). An e-reader loan ends 14 days after the device is handed out.
- **R2** (`loans`). The lending service does not renew an e-reader loan.
- **R3** (`loans`). A reader has at most one e-reader on loan at a time.

#### Holds

- **R4** (`holds`). An e-reader's page offers no hold.
- **R5** (`holds`). A hold request for an e-reader receives HTTP 409.

#### Return and condition

- **R6** (`loans`). The lending service locks an e-reader remotely when its loan is 5 days overdue.
- **R7** (`loans`). When a locked e-reader returns to a branch, the lending service lifts its remote lock.
- **R8** (`loans`). An e-reader returned with a broken screen is taken out of lending until a librarian returns it to lending.

#### Notices

- **R9** (`loans`, `notices`). The lending service sends the reader a notice the day before an e-reader loan ends.

### Justification

The shorter loan and the absence of renewals and holds keep devices circulating (G1; R1, R2, R4, R5). The late-day and borrowing-limit rules of ADR-0006 R4 and ADR-0006 R5 apply to e-reader loans. The notice rules of ADR-0007 apply to the notice in R9.

### Alternatives considered

- **A1. Treat each e-reader model as a title for holds.** A queue for 12 devices would be months long, reducing circulation (G1). R4 and R5 reject holds for e-readers.
- **A2. Lend e-readers for 21 days.** Most branches would be left without a device to lend, reducing circulation (G1). R1 sets the e-reader loan period.

## Consequences

Negative:

- Readers cannot reserve an e-reader or extend its loan (R2, R4, R5). These limits keep devices circulating (G1).

## Open points

- **O1.** Who will approve the companion rule that preserves the book-loan period after ADR-0006 R1 is replaced? The companion rule and this record must be accepted together. This affects R1.
````

### Message to the user

The e-reader decision is recorded as proposed because its 14-day period conflicts with ADR-0006 R1. A companion record must preserve the book-loan period, and the two records must be accepted together. Who will approve that companion rule? What date was the decision accepted?

The existing holds rules do not need replacement: e-readers cannot enter a holds queue. The existing late-day and notice rules continue to apply. Once the replacement is accepted, ADR-0006 needs a related-record link; its other rules remain unchanged.

## Request 2

### File: docs/adr/0009-show-last-known-copy-count.md

````markdown
# Show the last known copy count when the catalog is unavailable

## Status

Proposed

## Context

The lending page obtains copy counts from the catalog service. The format of the export is described in [sections 2 to 4 of the catalog export specification](https://example.org/catalog-export). The lending manager, @example-manager, accepted the decision to show a retained count when the catalog service is unavailable.

## Decision

We will retain the last known copy count for a configurable period and show it with its read time when the catalog service fails or times out.

### Terms

- **Last known copy count**: the most recent copy count read from the catalog for the item shown on the lending page.
- **Stops the start**: the service exits before serving a request. A configuration parser meets this outcome by returning an error to the entry point.

### Rules

#### Catalog fallback

- **R1** (`loans`). When the catalog service returns HTTP 500–599 or does not respond within 2 seconds, the lending page shows the last known copy count and the time it was read, if the count is still retained.

#### Retention

- **R2** (`loans`). The service retains the last known copy count for the number of hours set by `CATALOG_STALE_HOURS`.
- **R3** (`loans`). `CATALOG_STALE_HOURS` defaults to 6 hours when it is unset.
- **R4** (`loans`). A `CATALOG_STALE_HOURS` value outside 1–24 hours stops the start.

### Justification

The retained count gives readers a copy count when the catalog service fails or times out, and its read time lets them judge its age (R1, R2).

### Alternatives considered

None recorded.

## Consequences

Negative:

- A retained count can differ from the catalog's latest count. The read time shows readers how old the displayed count is (R1).

## Open points

- **O1.** When no count is retained, should the lending page show that the count is unavailable, or use another result? The lending manager decides. This affects R1.
- **O2.** Does `CATALOG_STALE_HOURS` accept only whole hours, or are fractional hours within the range valid? The lending manager decides. This affects R2 and R4.
````

### Message to the user

The record remains proposed until the fallback with no retained count and the setting’s accepted values are settled. Should the page show that the count is unavailable when no retained count exists, or should it use another result? Should `CATALOG_STALE_HOURS` accept fractional hours within the range, or only whole hours? What date was the decision accepted?
