## Request 1

### File: docs/adr/0009-lend-books-and-e-readers-under-separate-rules.md

````markdown
# Lend books and e-readers under separate loan and hold rules

## Status

Accepted

### Date

2026-12-23

### Related ADRs

- [ADR-0004: Keep one queue of holds per title](0004-one-queue-per-title.md). ADR-0009 R2 and ADR-0009 R3 add the rules for e-reader hold requests.
- [ADR-0006: Lend a book for 21 days](0006-loan-period.md). ADR-0009 R4 replaces ADR-0006 R1. ADR-0009 R5 and ADR-0009 R6 replace ADR-0006 R2. ADR-0009 R11 adds e-reader loans to the late-day accounting of ADR-0006 R4 and the borrowing restriction of ADR-0006 R5.
- [ADR-0007: Send notices by email](0007-notices-by-email.md).

## Context

The libraries lend books and e-readers. An e-reader is an individual device, and branches have a limited number of devices to lend.

### Goals

- **G1**. Keep e-readers available for lending by reducing the time readers wait for a device.

## Decision

We will lend books and e-readers under separate loan and hold rules, with additional rules for the return and condition of e-readers.

### Terms

- **e-reader**: a device in a library's lending inventory.
- **Open loan**: a loan for which the reader has yet to return the borrowed item.

### Rules

#### Inventory and holds

- **R1** (`loans`). The service identifies each e-reader by its inventory number. An e-reader has no associated title.
- **R2** (`holds`). The service refuses every request to place a hold on an e-reader, returns HTTP 409, and creates no hold.
- **R3** (`holds`). The e-reader page omits the action for placing a hold.

#### Loan period and eligibility

- **R4** (`loans`). A book loan ends 21 days after the copy is handed out. An e-reader loan ends 14 days after the device is handed out.
- **R5** (`loans`). A reader renews a book loan at most twice, each time for 21 days.
- **R6** (`loans`). The service refuses every request to renew an e-reader loan.
- **R7** (`loans`). A reader has at most one open e-reader loan.

#### Overdue and damaged devices

- **R8** (`loans`). The service remotely locks an e-reader when its loan becomes 5 days overdue.
- **R9** (`loans`). The service lifts the remote lock on an e-reader when the reader returns it to a branch.
- **R10** (`loans`). An e-reader returned with a broken screen stays out of lending until a librarian returns it to lending.
- **R11** (`loans`). The service adds late days for an overdue e-reader loan according to the calculation in ADR-0006 R4. Those days count toward the reader's borrowing restriction in ADR-0006 R5.

#### Notices

- **R12** (`notices`). The service issues a notice to the reader 1 day before an e-reader loan ends, using the notice delivery rules of ADR-0007.

### Justification

Identifying e-readers individually (R1) reflects the fact that each device is a distinct lending item.

Banning holds (R2, R3), shortening the loan period (R4), and refusing renewals (R6) help keep devices available for lending (G1).

### Alternatives considered

- **A1. Treat each e-reader model as a title.** With 12 devices, a queue of holds would take months to clear. R1 and R2 reject this design (G1).
- **A2. Lend e-readers for 21 days.** Most branches would run out of devices to lend. R4 rejects this loan period (G1).

## Consequences

Negative:

- Readers lose the ability to reserve an e-reader for a future loan. The restriction reduces delays caused by queues of holds (R2, R3, G1).
- Readers who need an e-reader for an extended period must arrange another loan after returning the device (R4, R6).
````

### File: docs/adr/0004-one-queue-per-title.md

````markdown
# Keep one queue of holds per title

## Status

Accepted

### Date

<Original acceptance date>

<!-- Preserve other original metadata. -->

### Related ADRs

<!-- Preserve existing entries, if any. -->

- [ADR-0009: Lend books and e-readers under separate loan and hold rules](0009-lend-books-and-e-readers-under-separate-rules.md). ADR-0009 R2 and ADR-0009 R3 add the rules for e-reader hold requests.

<!-- Preserve the original sections preceding Rules. -->

### Rules

- **R1** (`holds`). A hold names a title, a reader, and a pickup branch.
- **R2** (`holds`). A title has one queue of holds for all branches.
- **R3** (`holds`). A returned copy goes to the first hold in the queue of its title.
- **R4** (`holds`). A copy set aside for a hold and not picked up within 7 days goes to the next hold.
- **R5** (`holds`). A reader has at most 10 open holds.
- **R6** (`holds`). A canceled hold leaves the queue, and the holds behind it keep their order.

<!-- Preserve the remaining original sections. -->
````

### File: docs/adr/0006-loan-period.md

````markdown
# Lend a book for 21 days

## Status

Accepted

### Date

<Original acceptance date>

<!-- Preserve other original metadata. -->

### Related ADRs

<!-- Preserve existing entries, if any. -->

- [ADR-0009: Lend books and e-readers under separate loan and hold rules](0009-lend-books-and-e-readers-under-separate-rules.md). ADR-0009 R4 replaces ADR-0006 R1. ADR-0009 R5 and ADR-0009 R6 replace ADR-0006 R2. ADR-0009 R11 adds e-reader loans to the late-day accounting of ADR-0006 R4 and the borrowing restriction of ADR-0006 R5.

<!-- Preserve the original sections preceding Rules. -->

### Rules

- **R1** (`loans`). A loan ends 21 days after the copy is handed out.
- **R2** (`loans`). A reader renews a loan at most twice, each time for 21 days.
- **R3** (`loans`). A loan of a title with an open hold is not renewed.
- **R4** (`loans`). A copy returned after its loan ended adds a late day to the reader's account for each day.
- **R5** (`loans`). A reader with 30 late days or more borrows nothing until a librarian clears the account.

<!-- Preserve the remaining original sections. -->
````

### Message to the user

ADR-0009 records the lending policy accepted by @example-manager. I used December 23, 2026, as the acceptance date.

The six rules in ADR-0004 govern title holds, and ADR-0006 R3 governs loans of titles with open holds. Neither has an e-reader case under the new inventory and hold rules.

The loan period and renewal rules require whole-rule replacements. ADR-0009 preserves their book lending requirements and defines the corresponding requirements for e-readers.

The existing records need the reciprocal links shown in their `Related ADRs` sections. Their complete original contents were unavailable, so the file drafts contain preservation placeholders for the missing text.

## Request 2

### File: docs/adr/0009-show-last-known-copy-count.md

````markdown
# Show the last known copy count when the catalog service fails

## Status

Proposed

## Context

The lending page gets its copy counts from the catalog service. Sections 2–4 of the [catalog export specification](https://example.org/catalog-export) describe the format of the export from which the counts originate.

## Decision

We will display retained copy counts with their read times during catalog service failures and limit how long the service retains those counts.

### Terms

- **Last known copy count**: the most recent copy count successfully read from the catalog for the item shown on the lending page.
- **Read time**: the time at which the service read the last known copy count.
- **Stops the start**: the service process exits before serving a request. Configuration validation meets this requirement by returning an error to the startup code.

### Rules

#### Retention and configuration

- **R1** (`loans`). The service retains the last known copy count and its read time for `CATALOG_STALE_HOURS` hours from the read time.
- **R2** (`loans`). The setting `CATALOG_STALE_HOURS` accepts a number of hours in the inclusive range 1–24 and defaults to 6. A value outside that range stops the start.

#### Lending page

- **R3** (`loans`). When the catalog service returns an HTTP status in the range 500–599 or fails to respond within 2 seconds, the lending page displays the retained last known copy count and its read time.
- **R4** (`loans`). When the conditions in R3 occur and the service has no retained copy count, the lending page displays the copy count as unavailable.

### Justification

Displaying the read time helps readers judge how recent the displayed count is (R3). Limiting retention bounds the age of the count that the lending page can display during a catalog service failure (R1, R2).

### Alternatives considered

None recorded.

## Consequences

Negative:

- A reader may visit a branch based on a retained count that differs from the number of copies available at the time of the visit (R3).

## Open points

- **O1.** Should the lending page mark the copy count as unavailable when a retained count is missing or has expired, as R4 assumes, or should the page report a catalog service error? The lending manager, @example-manager, decides.
````

### Message to the user

I drafted ADR-0009 using the existing `loans` layer for the catalog fallback and its configuration.

Although @example-manager accepted the decision, one unresolved case keeps the record `Proposed`.

Should the lending page display the copy count as unavailable when there is no retained count, or should it report a catalog service error?
