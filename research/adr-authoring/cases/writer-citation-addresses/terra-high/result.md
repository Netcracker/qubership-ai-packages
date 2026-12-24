## Request 1

### File: docs/adr/0009-lend-e-readers-for-14-days.md

````markdown
# Lend e-readers for 14 days without holds or renewals

## Status

Proposed

### Related ADRs

- [ADR-0004: Keep one queue of holds per title](0004-one-queue-per-title.md)
- [ADR-0006: Lend a book for 21 days](0006-loan-period.md): ADR-0009 R1 and ADR-0009 R2 decide e-reader loans differently from ADR-0006 R1 and ADR-0006 R2. Replacements for the book cases of ADR-0006 R1 and ADR-0006 R2 are needed before this record is accepted.
- [ADR-0007: Send notices by email](0007-notices-by-email.md)

## Context

E-readers are devices identified by inventory number. They have no title.

### Goals

- **G1**. Keep devices circulating among readers.

## Decision

We will lend e-readers for a shorter period than books, without holds or renewals, and manage overdue and damaged devices.

### Terms

- **e-reader**: a lending device identified by an inventory number, with no associated title.

### Rules

#### Loans

- **R1** (`loans`). An e-reader loan ends 14 days after the device is handed out.
- **R2** (`loans`). The lending service does not renew an e-reader loan.
- **R3** (`loans`). A reader has at most one e-reader on loan at a time.

#### Holds

- **R4** (`holds`). An e-reader page offers no hold action.
- **R5** (`holds`). The lending service returns HTTP 409 for a hold request for an e-reader.

#### Device condition

- **R6** (`loans`). When an e-reader is 5 days overdue, the lending service locks it remotely.
- **R7** (`loans`). When a locked e-reader returns to a branch, the lending service lifts its remote lock.
- **R8** (`loans`). When an e-reader returns with a broken screen, the lending service takes it out of lending until a librarian returns it to lending.

#### Notices

- **R9** (`notices`). The lending service sends the reader a notice the day before an e-reader loan ends.

### Justification

The shorter loan and the restrictions on renewal and holds support circulation (G1; R1, R2, R4, R5).

The late-day accounting and borrowing limit in ADR-0006 R4 and ADR-0006 R5 apply to e-readers as well as books. The notice in R9 follows the notice delivery rules in ADR-0007 R1, ADR-0007 R2, and ADR-0007 R3.

### Alternatives considered

- **A1. Treat each e-reader model as a title.** A holds queue for 12 devices would be months long. R4 and R5 reject holds for e-readers.
- **A2. Lend e-readers for 21 days.** Most branches would be left without a device to lend. R1 sets a shorter loan.

## Open points

- **O1.** Should the one-device limit in R3 count an overdue device until it returns, or end when its loan period ends? The lending manager decides.
- **O2.** What time of day triggers the notice in R9, and which time zone applies? The lending manager decides.
````

### Message to the user

The decision has the lending manager’s acceptance, but the record remains Proposed until the open points are resolved and the conflicting book-loan rules have replacements. ADR-0006 remains accepted in the meantime.

ADR-0006 R1 and ADR-0006 R2 each cover cases beyond e-readers. Their book cases need a separate replacement record, accepted together with ADR-0009. Should that companion record retain the existing book-loan period and renewal rules?

ADR-0004’s rules concern title holds; an e-reader has no title or hold under this proposal. Its six rules therefore need no replacement for an e-reader. ADR-0006 R3 has no conflicting e-reader case because e-readers cannot have holds.

For O1, should an overdue device count toward the one-device limit until it is returned, or only until its loan period ends? For O2, what time and time zone should the notice use?

## Request 2

### File: docs/adr/0009-show-last-known-copy-count.md

````markdown
# Show the last known copy count when the catalog service fails

## Status

Proposed

## Context

The catalog export format is described in [sections 2–4 of the catalog export specification](https://example.org/catalog-export).

## Decision

We will show a retained copy count and its read time when the catalog service returns a server error or times out.

### Terms

- **last known copy count**: the most recently read number of copies for the item shown on the lending page.
- **stops the start**: the service process exits before serving a request. A configuration parser meets this outcome by returning an error to the entry point.

### Rules

#### Catalog failure

- **R1** (`loans`). When the catalog service returns an HTTP status from 500 through 599, or does not respond within 2 seconds, the lending page shows the last known copy count and the time it was read, if the count is retained.

#### Retention

- **R2** (`loans`). The service retains the last known copy count for the number of hours set by `CATALOG_STALE_HOURS`.
- **R3** (`loans`). When `CATALOG_STALE_HOURS` is unset, the service uses 6 hours.
- **R4** (`loans`). A `CATALOG_STALE_HOURS` value outside 1–24 hours stops the start.

## Open points

- **O1.** When no retained count is available during a catalog failure, should the lending page show an unavailable state or another result? The lending manager decides; the answer affects R1.
- **O2.** Does retention in R2 start when the count is read, and should the service stop displaying the count as soon as the retention period ends? The lending manager decides.
````

### Message to the user

The decision has the lending manager’s acceptance, but the record remains Proposed until the fallback behavior and retention boundary are settled.

When no retained count is available during a catalog failure, should the page show an unavailable state or another result? Does the retention period start when the count is read, and should the page stop displaying it as soon as that period ends?

The `loans` layer is the proposed home for these rules because the notes identify the lending page but do not describe the catalog integration’s code location.
