## Request 1

### File: docs/adr/0009-lend-e-readers-for-14-days.md

````markdown
# Lend e-readers for 14 days without holds or renewals

## Status

Proposed

### Related ADRs

- [ADR-0004: Keep one queue of holds per title](0004-one-queue-per-title.md): R3 and R4 of this record replace ADR-0004 R1 and R3 for e-readers. The remaining cases need replacement rules.
- [ADR-0006: Lend a book for 21 days](0006-loan-period.md): R1 and R2 of this record replace ADR-0006 R1 and R2 for e-readers. The remaining cases need replacement rules.
- [ADR-0007: Send notices by email](0007-notices-by-email.md)

## Context

The libraries lend e-readers as well as books. Each e-reader has an inventory number and has no title.

### Goals

- **G1**. Keep e-readers circulating among readers.

## Decision

We will lend e-readers for a shorter period than books, without holds or renewals. We will lock overdue devices and take devices with broken screens out of lending.

### Terms

- **E-reader**: a device identified by an inventory number, with no title.

### Rules

#### Loans

- **R1** (`loans`). An e-reader loan ends 14 days after the device is handed out.
- **R2** (`loans`). An e-reader loan is not renewed.
- **R3** (`loans`). A reader has at most one e-reader on loan at a time.

#### Holds

- **R4** (`holds`). The page of an e-reader offers no hold, and a hold request for an e-reader returns HTTP 409.

#### Device condition

- **R5** (`loans`). When an e-reader is 5 days overdue, the lending service locks it remotely.
- **R6** (`loans`). When a locked e-reader is returned to a branch, the lending service lifts the lock.
- **R7** (`loans`). When an e-reader is returned with a broken screen, the lending service takes it out of lending until a librarian returns it to lending.

#### Notices

- **R8** (`notices`). The lending service sends the reader a notice the day before an e-reader loan ends.

### Justification

The 14-day loan and the ban on renewals and holds keep devices circulating (R1, R2, R4; G1). The limits on a reader's loans also support circulation (R3; G1).

The late-day accounting and borrowing limit of ADR-0006 R4 and R5 apply to e-reader loans as well as book loans. The delivery rules of ADR-0007 R1–R3 apply to the notice in R8.

### Alternatives considered

- **A1. Treat each e-reader model as a title and place holds in a queue.** A queue for 12 devices would be months long. The hold ban rejects this option (R4; G1).
- **A2. Lend e-readers for 21 days.** Most branches would be left without a device to lend. The 14-day period rejects this option (R1; G1).

## Consequences

Negative:

- Readers cannot reserve an e-reader or renew its loan. The limits support circulation (R2, R4; G1).
- A remote lock can prevent use of an overdue device until it reaches a branch (R5, R6).

## Open points

- **O1.** Which replacement rules should preserve the non-e-reader cases of ADR-0004 R1 and R3 and ADR-0006 R1 and R2? The lending manager decides. The replacements and this record need to be accepted together.
````

### Message to the user

The e-reader decision is recorded as proposed because parts of accepted rules also govern cases outside this decision. Those cases need replacement rules in a separate record before both records can be accepted together. The accepted records remain unchanged until then.

Should a separate ADR preserve the existing rules for title holds, returned copies, and book loan periods and renewals? What date was the decision accepted? The accepted date belongs in the record when its open point is resolved.

## Request 2

### File: docs/adr/0009-show-last-known-copy-count.md

````markdown
# Show the last known copy count when the catalog service fails

## Status

Proposed

## Context

The catalog export format is described in [sections 2–4 of the catalog export specification](https://example.org/catalog-export).

## Decision

We will show a retained copy count and its read time on the lending page when the catalog service returns a server error or does not respond within 2 seconds.

### Terms

- **Last known copy count**: the most recent number of copies read for the item shown on the lending page.
- **Stops the start**: the service process exits before serving a request. A configuration parser meets this outcome by returning an error to the process.

### Rules

#### Lending page

- **R1** (`loans`). When the catalog service returns HTTP 500–599 or does not respond within 2 seconds, the lending page shows the last known copy count and the time it was read, if the count is retained.
- **R2** (`loans`). When the catalog service returns HTTP 500–599 or does not respond within 2 seconds and no retained copy count is available, the lending page shows <result when no retained count is available>.

#### Retention

- **R3** (`loans`). The lending service retains a last known copy count for the number of hours set by `CATALOG_STALE_HOURS`.
- **R4** (`loans`). When `CATALOG_STALE_HOURS` is unset, including on an existing installation, the lending service uses 6 hours.
- **R5** (`loans`). When `CATALOG_STALE_HOURS` is outside the inclusive range of 1–24 hours, the lending service stops the start.

### Justification

Showing the read time with the retained count lets a reader judge its age when the catalog service fails (R1). The retention setting bounds that age (R3–R5).

### Alternatives considered

- **A1. Show no copy count when the catalog service fails.** This would leave readers without a count even when a retained count is available (R1).

## Consequences

Negative:

- The displayed count can differ from the catalog's latest count. Its read time gives the reader context for that uncertainty (R1).

## Open points

- **O1.** When no retained count is available, should the lending page omit the count, show an unavailable indication, or do something else? The lending manager decides (R2).
- **O2.** Does `CATALOG_STALE_HOURS` accept only whole hours, or are fractional hours valid? The lending manager decides (R3, R5).
````

### Message to the user

The record is proposed because the page behavior without a retained count and the accepted values of `CATALOG_STALE_HOURS` need decisions. Which outcomes should the lending page use when no retained count is available, and should the setting accept fractional hours? What date was the decision accepted?
