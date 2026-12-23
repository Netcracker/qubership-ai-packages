## Request 1

### File: docs/adr/0009-book-and-e-reader-lending.md

````markdown
# Apply separate lending and hold rules to books and e-readers

## Status

Accepted

### Date

2026-12-23

### Related ADRs

- [ADR-0004: Keep one queue of holds per title](0004-one-queue-per-title.md): replaces it whole. R1–R6 preserve its hold rules for books, and R10–R12 govern e-readers.
- [ADR-0006: Lend a book for 21 days](0006-loan-period.md): replaces ADR-0006 R1–R3 with R7–R9 and R13–R14. R19–R20 extend its late-day accounting and borrowing limit to e-readers.
- [ADR-0007: Send notices by email](0007-notices-by-email.md)

## Context

The libraries lend books and have a limited supply of e-readers at their branches.

### Goals

- **G1**. Keep e-readers circulating so branches have devices available to lend.

## Decision

We will retain title-based holds and existing loan terms for books. We will lend e-readers by inventory number under separate loan terms without holds.

### Terms

- **book copy**: an individual physical copy of a book.
- **book hold**: a hold on a book title.
- **e-reader**: a device in the library's lending inventory intended for reading electronic books.

### Rules

#### Book holds

- **R1** (`holds`). A book hold names a title, a reader, and a pickup branch.
- **R2** (`holds`). A book title has one queue of holds for all branches.
- **R3** (`holds`). A returned book copy goes to the first hold in the queue of its title.
- **R4** (`holds`). A book copy set aside for a hold and not picked up within 7 days goes to the next hold.
- **R5** (`holds`). A reader has at most 10 open book holds.
- **R6** (`holds`). A canceled book hold leaves the queue, and the holds behind it keep their order.

#### Book loans

- **R7** (`loans`). A book loan ends 21 days after the copy is handed out.
- **R8** (`loans`). A reader renews a book loan at most twice, each time for 21 days.
- **R9** (`loans`). A loan of a book title with an open hold is not renewed.

#### E-reader inventory and holds

- **R10** (`loans`, `holds`). The service identifies each e-reader by its inventory number and associates no title with it.
- **R11** (`holds`). The service omits the hold action from the page of each e-reader.
- **R12** (`holds`). The service rejects a hold request for an e-reader with HTTP 409 without creating a hold.

#### E-reader loans

- **R13** (`loans`). An e-reader loan ends 14 days after the device is handed out.
- **R14** (`loans`). The service refuses all renewals of e-reader loans.
- **R15** (`loans`). A reader has at most one e-reader on loan at a time.
- **R16** (`loans`). The service remotely locks an e-reader when its loan becomes 5 days overdue.
- **R17** (`loans`). The service lifts the remote lock when the e-reader is returned to a branch.
- **R18** (`loans`). When an e-reader is returned with a broken screen, the service excludes it from lending until a librarian returns it to lending.

#### Late days

- **R19** (`loans`). For an overdue e-reader returned to a branch, the service adds late days to the reader's account using the calculation in ADR-0006 R4.
- **R20** (`loans`). The service uses the total late days from book and e-reader loans to determine borrowing eligibility under ADR-0006 R5.

#### Notices

- **R21** (`loans`, `notices`). The service issues a notice to the reader on the day before an open e-reader loan ends, using the recipient, retry, and missing-email behavior of ADR-0007 R1–R3.

### Justification

Excluding e-readers from hold queues (R10–R12) avoids long waits for a limited number of devices. Shorter loans without renewals (R13–R14) allow branches to lend each device more frequently (G1).

### Alternatives considered

- **A1. Treat each e-reader model as a book title.** A hold queue for a model with 12 devices would result in months of waiting (G1). R10–R12 exclude this design.
- **A2. Lend e-readers for 21 days.** Most branches would be left without a device to lend (G1). R13 excludes this loan period.

## Consequences

Negative:

- A reader may visit a branch and find every e-reader on loan because devices cannot be reserved (R11–R12).
- Readers who need more time with an e-reader must return the device at the end of their loan (R13–R14).
- Branches need remote device management to enforce overdue locks and lift them on return (R16–R17).
````

### File: docs/adr/0004-one-queue-per-title.md

````markdown
# Keep one queue of holds per title

## Status

Superseded

### Date

<original acceptance date>

### Related ADRs

- [ADR-0009: Apply separate lending and hold rules to books and e-readers](0009-book-and-e-reader-lending.md): replaced whole by it. ADR-0009 R1–R6 replace R1–R6 for books, and ADR-0009 R10–R12 govern e-readers.

## Context

<!-- Preserve the original context and any goals. -->

## Decision

<!-- Preserve the original decision and any terms. -->

### Rules

#### Holds

- **R1** (`holds`). A hold names a title, a reader, and a pickup branch.
- **R2** (`holds`). A title has one queue of holds for all branches.
- **R3** (`holds`). A returned copy goes to the first hold in the queue of its title.
- **R4** (`holds`). A copy set aside for a hold and not picked up within 7 days goes to the next hold.
- **R5** (`holds`). A reader has at most 10 open holds.
- **R6** (`holds`). A canceled hold leaves the queue, and the holds behind it keep their order.

<!-- Preserve the remaining original sections verbatim. -->
````

### File: docs/adr/0006-loan-period.md

````markdown
# Lend a book for 21 days

## Status

Accepted

### Date

<original acceptance date>

### Related ADRs

- [ADR-0009: Apply separate lending and hold rules to books and e-readers](0009-book-and-e-reader-lending.md): replaces R1–R3 with ADR-0009 R7–R9 and R13–R14. ADR-0009 R19–R20 extend the late-day accounting and borrowing limit of R4–R5 to e-readers.

## Context

<!-- Preserve the original context and any goals. -->

## Decision

<!-- Preserve the original decision and any terms. -->

### Rules

#### Loans

- **R1** (`loans`). A loan ends 21 days after the copy is handed out.
- **R2** (`loans`). A reader renews a loan at most twice, each time for 21 days.
- **R3** (`loans`). A loan of a title with an open hold is not renewed.
- **R4** (`loans`). A copy returned after its loan ended adds a late day to the reader's account for each day.
- **R5** (`loans`). A reader with 30 late days or more borrows nothing until a librarian clears the account.

<!-- Preserve the remaining original sections verbatim. -->
````

### Message to the user

ADR-0009 records the lending policy accepted by @example-manager.

It supersedes ADR-0004 in full and replaces ADR-0006 R1–R3. The replacement rules explicitly cover both books and e-readers, so the existing book policies continue to bind changes.

I used December 23, 2026, as the acceptance date. The earlier records' original dates and additional sections were unavailable, so the placeholders identify material to preserve verbatim.

## Request 2

### File: docs/adr/0009-catalog-copy-count-fallback.md

````markdown
# Display the last known copy count during catalog service failures

## Status

Accepted

### Date

2026-12-23

## Context

The lending page depends on the catalog service for copy counts. Sections 2–4 of the [catalog export specification](https://example.org/catalog-export) describe the format of the export that supplies these counts.

## Decision

We will retain the last known copy count for a configurable period and display it with its read time during catalog service failures.

### Terms

- **last known copy count**: the number of copies most recently read successfully for the count requested by the lending page.
- **stops the start**: the service process exits before serving requests. A configuration parser meets this outcome by returning an error to the startup code.

### Rules

#### Retention

- **R1** (`loans`). The setting `CATALOG_STALE_HOURS` specifies a retention period in hours, with an inclusive range of 1–24 hours and a default of 6 hours. A value outside this range stops the start.
- **R2** (`loans`). The service retains the last known copy count and its read time for the period configured by R1, measured from the time the count was read.

#### Display

- **R3** (`loans`). If the catalog service returns an HTTP status of 500–599 or fails to respond within 2 seconds of a request, the lending page displays the last known copy count and its read time while the count is retained under R2.

### Justification

Displaying a retained count allows the lending page to provide copy information during a catalog service failure. The read time lets readers judge the age of that information (R3), and the retention period limits how old it can be (R1–R2).

### Alternatives considered

No rejected alternatives are recorded in the decision notes.

## Consequences

Negative:

- The number of available copies may change after the recorded read time. A reader may therefore visit a branch based on outdated availability information (R3).
````

### Message to the user

ADR-0009 records the fallback policy accepted by @example-manager, including the retention setting, startup validation, and catalog export reference.

I used December 23, 2026, as the acceptance date. The fallback applies while a retained copy count is available.
