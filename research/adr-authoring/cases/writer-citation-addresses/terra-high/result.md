## Request 1

### File: docs/adr/0009-lend-e-readers.md

````markdown
# Lend e-readers for 14 days without holds or renewals

## Status

Proposed

### Related ADRs

- [ADR-0004: Keep one queue of holds per title](0004-one-queue-per-title.md)
- [ADR-0006: Lend a book for 21 days](0006-loan-period.md): ADR-0009 R1 and a companion replacement for book loans together replace ADR-0006 R1; ADR-0009 R2 and a companion replacement for book loans together replace ADR-0006 R2.
- [ADR-0007: Send notices by email](0007-notices-by-email.md)

## Context

An e-reader is a device identified by an inventory number. It has no title. The rules of ADR-0004 concern holds for titles, so they do not apply to e-readers. ADR-0006 R3 concerns a title with an open hold and therefore does not apply to an e-reader.

### Goals

- **G1**. Keep e-readers circulating among readers.

## Decision

We will lend e-readers for a shorter period than books, without holds or renewals. We will apply device-specific controls to overdue and damaged e-readers.

### Rules

#### Loans

- **R1** (`loans`). An e-reader loan ends 14 days after the device is handed out.
- **R2** (`loans`). The lending service does not renew an e-reader loan.
- **R3** (`loans`). The lending service allows a reader to have at most one e-reader on loan at a time.

#### Holds

- **R4** (`holds`). The page of an e-reader does not offer a hold.
- **R5** (`holds`). The lending service responds with HTTP 409 to a request to place a hold on an e-reader.

#### Overdue and damaged devices

- **R6** (`loans`). When an e-reader is 5 days overdue, the lending service locks it remotely.
- **R7** (`loans`). When a locked e-reader is returned to a branch, the lending service lifts its remote lock.
- **R8** (`loans`). An e-reader returned with a broken screen is taken out of lending until a librarian returns it to lending.

#### Notices

- **R9** (`notices`). The lending service sends the reader a notice the day before an e-reader loan ends.

### Justification

The hold ban and the shorter loan without renewal support circulation (G1; R1, R2, R4, R5).

The late-day and borrowing-limit rules in ADR-0006 R4 and ADR-0006 R5 apply to e-reader loans as well as book loans. The notice delivery rules in ADR-0007 apply to the notice in R9.

### Alternatives considered

- **A1. Treat each e-reader model as a title.** A queue for 12 devices would be months long. The hold ban rejects this approach (R4, R5).
- **A2. Lend e-readers for 21 days.** Most branches would be left without a device to lend. R1 rejects this loan period.

## Open points

- **O1.** The lending manager needs to approve a companion record that preserves the book-loan cases of ADR-0006 R1 and ADR-0006 R2. Should those cases remain as they are? The companion record and this record need to be accepted together; until then, ADR-0006 R1 and ADR-0006 R2 continue to bind.
- **O2.** For R6, does “5 days overdue” mean 120 hours after the loan ends, or the start of the fifth calendar day after it ends? The lending manager decides.
- **O3.** For R8, how is a broken screen recorded so that the lending service takes the device out of lending: does a librarian mark it at return, or is another signal used? The lending manager decides.
````

### Message to the user

The e-reader record is proposed because the open points need decisions. ADR-0006 R1 and ADR-0006 R2 cover book loans as well as e-reader loans, so replacing them also requires a companion record preserving the book-loan cases. Please confirm that those cases stay as they are and approve the two records together.

Please also decide how to measure five days overdue and how a broken screen is recorded at return. Once both records are accepted, ADR-0006 needs a backlink naming the replacements. The existing accepted records otherwise remain unchanged.

## Request 2

### File: docs/adr/0009-show-last-known-copy-count.md

````markdown
# Show the last known copy count when the catalog service fails

## Status

Proposed

## Context

The [catalog export specification, sections 2–4](https://example.org/catalog-export), describes the format of the export that supplies copy counts.

## Decision

We will show a time-stamped last known copy count on the lending page when the catalog service returns a server error or times out.

### Terms

- **Last known copy count**: the most recently read number of copies for the item shown on the lending page.
- **Stops the start**: the process exits before serving a request. A configuration parser meets this outcome by returning an error to the process.

### Rules

#### Catalog failure

- **R1** (`loans`). When the catalog service returns an HTTP status from 500 through 599, the lending page shows the last known copy count and the time it was read, if the count is still retained under R3.
- **R2** (`loans`). When the catalog service does not respond within 2 seconds, the lending page shows the last known copy count and the time it was read, if the count is still retained under R3.

#### Retention

- **R3** (`loans`). The lending service retains a last known copy count for the number of hours set by `CATALOG_STALE_HOURS`.
- **R4** (`loans`). The default value of `CATALOG_STALE_HOURS` is 6 hours, including for an existing installation that does not set it.
- **R5** (`loans`). A `CATALOG_STALE_HOURS` value outside the inclusive range of 1 through 24 hours stops the start.

## Open points

- **O1.** When no last known copy count exists or its retention period has expired, what should the lending page show after a catalog failure: an unavailable indication, a different fallback, or another result? The lending manager decides. The answer affects R1 and R2.
- **O2.** Does `CATALOG_STALE_HOURS` accept fractional hours, or only whole hours? The lending manager decides. The answer affects R3 and R5.
````

### Message to the user

The record is proposed until the fallback for a missing or expired count and the allowed precision of `CATALOG_STALE_HOURS` are settled. What should the page show when no retained count is available, and should the setting accept fractional hours?
