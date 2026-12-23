## Request 1

### File: docs/adr/0009-lend-e-readers.md

````markdown
# Lend e-readers for 14 days without holds or renewals

## Status

Proposed

### Related ADRs

- [ADR-0004: Keep one queue of holds per title](0004-one-queue-per-title.md)
- [ADR-0006: Lend a book for 21 days](0006-loan-period.md): R1 and R2 replace ADR-0006 R1 and R2 for e-readers. ADR-0006 R1–R3 need replacements for book loans before this record is accepted.
- [ADR-0007: Send notices by email](0007-notices-by-email.md)

## Context

An e-reader is a device identified by an inventory number. It has no title. The lending manager, @example-manager,
accepted the decision described here.

### Goals

- **G1**. Keep e-readers circulating among branches and readers.

## Decision

We will lend e-readers for a shorter period than books, without holds or renewals. We will apply device-specific
return and overdue handling.

### Terms

- **e-reader**: a lending device identified by an inventory number, with no title.

### Rules

#### Loans

- **R1** (`loans`). An e-reader loan ends 14 days after the device is handed out.
- **R2** (`loans`). The lending service does not renew an e-reader loan.
- **R3** (`loans`). The lending service permits a reader to have at most one e-reader on loan at a time.

#### Holds

- **R4** (`holds`). The page for an e-reader offers no hold.
- **R5** (`holds`). The lending service responds with HTTP 409 to a hold request for an e-reader.

#### Overdue devices and returns

- **R6** (`loans`). When an e-reader is 5 days overdue, the lending service locks it remotely.
- **R7** (`loans`). When an e-reader locked for being overdue returns to a branch, the lending service lifts the lock.
- **R8** (`loans`). When an e-reader is returned with a broken screen, the lending service takes it out of lending until
  a librarian returns it to lending.

#### Notices

- **R9** (`notices`). The notice service sends the reader a notice the day before an e-reader loan ends.

### Justification

The short loan and the ban on renewals and holds keep devices circulating (R1, R2, R4, R5; G1). A reader's device
limit also supports circulation (R3; G1).

The late-day accounting and borrowing limit are governed by ADR-0006 R4 and R5. The delivery of the notice is governed
by ADR-0007 R1–R3 (R9). The title and queue rules of ADR-0004 R1–R6 have no e-reader case because an e-reader has no
title and cannot be held (R4, R5).

### Alternatives considered

- **A1. Treat each e-reader model as a title and put devices in hold queues.** The team expected a queue for 12 devices
  to be months long. R4 and R5 reject holds for e-readers.
- **A2. Lend e-readers for 21 days.** The team expected most branches to be left without a device to lend. R1 rejects
  this loan period.

## Consequences

Negative:

- Readers cannot reserve an e-reader or extend its loan. The limits support circulation (R2, R4, R5; G1).
- Remote locking makes an overdue device unavailable to its borrower until the device returns to a branch (R6, R7).

## Open points

- **O1.** Should @example-manager approve a separate record that preserves ADR-0006 R1–R3 for book loans while
  excluding e-readers? ADR-0006 R1 conflicts with R1 until its replacement is accepted; the intended exclusion of
  e-readers from ADR-0006 R2 and R3 also needs to be recorded.
````

### Message to the user

The e-reader record remains Proposed despite the manager’s acceptance. ADR-0006 R1 applies to loans without an e-reader exception, so it conflicts with the new 14-day period. Its book-loan cases need a replacement in a separate record; the intended exclusion from ADR-0006 R2 and R3 needs the same treatment. The records must be accepted together. The accepted ADR-0006 stays unchanged until then, apart from the permitted backlink on acceptance.

Would you approve a separate record preserving the three book-loan rules while excluding e-readers?

## Request 2

### File: docs/adr/0009-show-last-known-copy-count.md

````markdown
# Show the last known copy count when the catalog service fails

## Status

Proposed

## Context

The lending page obtains copy counts from the catalog service. The numbers come from an export whose file format is
described in sections 2–4 of the [catalog export specification](https://example.org/catalog-export). The lending
manager, @example-manager, accepted the decision described here.

## Decision

We will show a retained copy count and its read time when the catalog service returns a server error or does not respond
within 2 seconds.

### Terms

- **stops the start**: the process exits before serving a request. A configuration parser meets this outcome by
  returning an error to the entry point.

### Rules

#### Copy counts

- **R1** (`loans`). When the catalog service returns an HTTP status from 500 through 599 or does not respond within
  2 seconds, the lending page shows the last known copy count and the time it was read, provided a retained count is
  available.
- **R2** (`loans`). The lending service retains a last known copy count for the number of hours set by
  `CATALOG_STALE_HOURS`.

#### Configuration

- **R3** (`loans`). When `CATALOG_STALE_HOURS` is unset, the lending service uses 6 hours.
- **R4** (`loans`). When `CATALOG_STALE_HOURS` is less than 1 hour or greater than 24 hours, the lending service stops
  the start.

### Justification

A retained count lets the lending page provide information during the catalog failures covered by R1. Its read time
lets a reader judge the age of that information (R1). The retention setting bounds its age while allowing deployments
to choose a period (R2–R4).

### Alternatives considered

- **A1. Show no copy count when the catalog service returns a server error or times out.** R1 retains information for
  the reader when a retained count is available.

## Consequences

Negative:

- A retained count can differ from the catalog's latest count. Its read time gives the reader context for that
  uncertainty (R1).

## Open points

- **O1.** When the catalog service fails and no retained count is available, should @example-manager choose a message
  that the count is unavailable or another page behavior? This affects R1.
- **O2.** Does @example-manager intend `CATALOG_STALE_HOURS` to accept fractional hours or only whole hours? This affects
  R2 and R4.
````

### Message to the user

The record remains Proposed because the behavior without a retained count and the setting’s allowed precision are unsettled. The export specification is linked as requested; its contents could not be checked without network access.

For a catalog failure with no retained count, should the page say the count is unavailable or use another behavior? Should `CATALOG_STALE_HOURS` accept fractional hours or only whole hours?

The rules use the existing `loans` layer for the lending page and its configuration. The repository checkout is unavailable, so confirm that layer against the implementation when it is available.
