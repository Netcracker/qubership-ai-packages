## Request 1

### File: docs/adr/0009-book-and-e-reader-lending.md

````markdown
# Apply separate loan and hold rules to books and e-readers

## Status

Accepted

### Date

2026-12-23

### Related ADRs

- [ADR-0004: Keep one queue of holds per title](0004-one-queue-per-title.md)
  - ADR-0009 R8 replaces ADR-0004 R1.
  - ADR-0009 R9 replaces ADR-0004 R2.
  - ADR-0009 R10 replaces ADR-0004 R3.
  - ADR-0009 R11 replaces ADR-0004 R4.
  - ADR-0009 R12 replaces ADR-0004 R5.
  - ADR-0009 R13 replaces ADR-0004 R6.
  - ADR-0009 R14 and ADR-0009 R15 add restrictions on e-reader holds.
- [ADR-0006: Lend a book for 21 days](0006-loan-period.md)
  - ADR-0009 R2 replaces ADR-0006 R1.
  - ADR-0009 R3 replaces ADR-0006 R2.
  - ADR-0009 R4 replaces ADR-0006 R3.
  - ADR-0009 R1, ADR-0009 R5, ADR-0009 R6, ADR-0009 R7, ADR-0009 R16, ADR-0009 R17, and ADR-0009 R18 add e-reader lending requirements.
  - ADR-0009 R19 extends the late-day accounting of ADR-0006 R4 to e-readers.
- [ADR-0007: Send notices by email](0007-notices-by-email.md)

## Context

The libraries lend both books and e-readers. The existing lending and hold policies were designed around book titles
and copies. The limited supply of e-readers makes their lending period important to availability across branches.

### Goals

- **G1**. Keep e-readers circulating so that readers can borrow them across branches.

## Decision

We will apply title-based loan and hold rules to books and device-specific lending rules to e-readers. Both types of
loan contribute to the reader's late-day balance.

### Terms

- **e-reader**: a physical electronic reading device that a library lends.

### Rules

#### Inventory

- **R1** (`loans`). Each e-reader has an inventory number and no associated title.

#### Loan periods and renewals

- **R2** (`loans`). A book loan ends 21 days after the copy is handed out.
- **R3** (`loans`). A reader renews a book loan at most twice, each time for 21 days.
- **R4** (`loans`). The lending service rejects a renewal of a book loan when its title has an open hold.
- **R5** (`loans`). An e-reader loan ends 14 days after the device is handed out.
- **R6** (`loans`). The lending service rejects every e-reader loan renewal.
- **R7** (`loans`). The lending service refuses to lend an e-reader to a reader who already has an unreturned e-reader.

#### Holds

- **R8** (`holds`). A hold names a book title, a reader, and a pickup branch.
- **R9** (`holds`). A book title has one queue of holds for all branches.
- **R10** (`holds`). A returned book copy goes to the first hold in the queue of its title.
- **R11** (`holds`). A book copy set aside for a hold and left uncollected for 7 days goes to the next hold.
- **R12** (`holds`). A reader has at most 10 open holds for book titles.
- **R13** (`holds`). A canceled hold for a book title leaves the queue, and the holds behind it keep their order.
- **R14** (`holds`). The page of an e-reader offers no option to place a hold.
- **R15** (`holds`). The service rejects a request to place a hold on an e-reader with HTTP 409.

#### Device condition

- **R16** (`loans`). The lending service remotely locks an e-reader when it remains unreturned 5 days after its loan ends.
- **R17** (`loans`). The lending service lifts an e-reader's remote lock when the device is returned to a branch.
- **R18** (`loans`). The lending service removes an e-reader returned with a broken screen from lending until a librarian
  restores it to lending.

#### Reader accounts and notices

- **R19** (`loans`). When a reader returns an overdue e-reader, the lending service applies the late-day calculation
  of ADR-0006 R4. It adds those days to the reader's account balance used for the borrowing restriction of ADR-0006 R5.
- **R20** (`loans`, `notices`). The service issues a notice to the reader the day before an e-reader loan ends. The notice
  follows the address selection of ADR-0007 R1, the retry policy of ADR-0007 R2, and the missing-address policy of
  ADR-0007 R3.

### Justification

Short loan periods without renewals (R5, R6) and the restriction on holds (R8, R14, R15) keep e-readers circulating
(G1). Limiting each reader to one device (R7) also distributes the available devices among more readers.

Remote locking encourages timely returns (R16, R17). Taking devices with broken screens out of lending protects
readers from receiving damaged devices (R18).

A shared late-day balance prevents the type of item a reader borrows from affecting the borrowing restriction (R19).
A notice before the loan ends gives the reader time to return the device (R20).

### Alternatives considered

- **A1. Represent each e-reader model as a title and allow holds.** Rejected by R1, R8, R14, and R15.
  The team estimated that a hold queue for 12 devices would last months, reducing access to devices (G1).
- **A2. Apply the book loan period to e-readers.** Rejected by R5. The team expected most branches to have no e-reader
  available for lending under this option (G1).

## Consequences

Negative:

- Readers who need an e-reader on a particular date may need to make additional visits to a branch to find an
  available device (R14, R15).
- The lending service needs to communicate with e-readers while they are away from a branch to enforce remote locking
  (R16, R17).
````

### File: docs/adr/0004-one-queue-per-title.md

````markdown
# Keep one queue of holds per title

## Status

Accepted

<!-- Retain the original date and other metadata. -->

### Related ADRs

<!-- Retain any existing entries. -->

- [ADR-0009: Apply separate loan and hold rules to books and e-readers](0009-book-and-e-reader-lending.md)
  - ADR-0009 R8 replaces ADR-0004 R1.
  - ADR-0009 R9 replaces ADR-0004 R2.
  - ADR-0009 R10 replaces ADR-0004 R3.
  - ADR-0009 R11 replaces ADR-0004 R4.
  - ADR-0009 R12 replaces ADR-0004 R5.
  - ADR-0009 R13 replaces ADR-0004 R6.
  - ADR-0009 R14 and ADR-0009 R15 add restrictions on e-reader holds.

<!-- Retain the original sections preceding Rules. -->

### Rules

<!-- Retain the original topic headings. -->

- **R1** (`holds`). A hold names a title, a reader, and a pickup branch.
- **R2** (`holds`). A title has one queue of holds for all branches.
- **R3** (`holds`). A returned copy goes to the first hold in the queue of its title.
- **R4** (`holds`). A copy set aside for a hold and not picked up within 7 days goes to the next hold.
- **R5** (`holds`). A reader has at most 10 open holds.
- **R6** (`holds`). A canceled hold leaves the queue, and the holds behind it keep their order.

<!-- Retain all original sections following Rules. -->
````

### File: docs/adr/0006-loan-period.md

````markdown
# Lend a book for 21 days

## Status

Accepted

<!-- Retain the original date and other metadata. -->

### Related ADRs

<!-- Retain any existing entries. -->

- [ADR-0009: Apply separate loan and hold rules to books and e-readers](0009-book-and-e-reader-lending.md)
  - ADR-0009 R2 replaces ADR-0006 R1.
  - ADR-0009 R3 replaces ADR-0006 R2.
  - ADR-0009 R4 replaces ADR-0006 R3.
  - ADR-0009 R1, ADR-0009 R5, ADR-0009 R6, ADR-0009 R7, ADR-0009 R16, ADR-0009 R17, and ADR-0009 R18 add e-reader lending requirements.
  - ADR-0009 R19 extends the late-day accounting of ADR-0006 R4 to e-readers.

<!-- Retain the original sections preceding Rules. -->

### Rules

<!-- Retain the original topic headings. -->

- **R1** (`loans`). A loan ends 21 days after the copy is handed out.
- **R2** (`loans`). A reader renews a loan at most twice, each time for 21 days.
- **R3** (`loans`). A loan of a title with an open hold is not renewed.
- **R4** (`loans`). A copy returned after its loan ended adds a late day to the reader's account for each day.
- **R5** (`loans`). A reader with 30 late days or more borrows nothing until a librarian clears the account.

<!-- Retain all original sections following Rules. -->
````

### Message to the user

ADR-0009 records the lending policy accepted by @example-manager. I used December 23, 2026, as the acceptance date.

The replacement rules preserve the existing policies for books and establish the separate policy for e-readers. ADR-0004 and ADR-0006 retain their `Accepted` status with reciprocal links documenting the partial replacements.

The supplied repository facts include the earlier records' rules but omit their other content. The two backlink edits therefore mark the original sections to retain verbatim. Can you provide the complete text of those records so I can supply their full revised contents?

## Request 2

### File: docs/adr/0009-catalog-availability-fallback.md

````markdown
# Show the last known copy count when the catalog service fails

## Status

Proposed

## Context

The lending page gets information about the number of copies from the catalog service. Temporary service failures
can prevent the lending page from retrieving a fresh count.

Sections 2–4 of the [catalog export specification](https://example.org/catalog-export) describe the format of the
export that supplies the counts.

## Decision

We will retain the last known copy count for a configurable period and use it on the lending page during catalog
service failures.

### Terms

- **last known copy count**: the most recent copy count successfully read for the item shown on the lending page.
- **stops the start**: the lending service exits before serving requests. A configuration parser meets this outcome
  by returning an error to its caller.

### Rules

#### Catalog failures

- **R1** (`loans`). When a catalog request receives HTTP status 500–599 or receives no response within 2 seconds,
  the lending page displays the last known copy count if it is still retained under R2, together with the time it
  was read. If no retained count is available, the page indicates that the count is unavailable.

#### Retention

- **R2** (`loans`). The lending service retains the last known copy count and its read time for
  `CATALOG_STALE_HOURS` hours from the time the count was read.
- **R3** (`loans`). The setting `CATALOG_STALE_HOURS` accepts values from 1 to 24 hours, inclusive, and defaults
  to 6 hours when absent. A value outside the accepted range stops the start.

### Justification

Using the last known copy count keeps availability information accessible during a temporary catalog failure (R1).
Displaying its read time lets the reader assess its age. The retention period bounds the age of the information
that the page can display (R2).

Validating the retention setting at startup prevents the service from running with a retention period outside the
agreed range (R3).

### Alternatives considered

The decision has no recorded rejected alternatives.

## Consequences

Negative:

- During a catalog failure, the lending page may display counts that exclude recent returns or include copies that
  have since been lent (R1, R2).

## Open points

- **O1.** Should the lending page indicate that the copy count is unavailable when no retained count exists, as R1
  assumes, or should the request for the lending page fail? The lending manager, @example-manager, decides.
  This affects R1.
````

### Message to the user

ADR-0009 captures the catalog fallback, retention settings, and reference to the export specification.

I kept the record `Proposed` pending one clarification. When the catalog fails and the last known count is missing or has expired, should the lending page display that the count is unavailable, or should the page request fail?

What alternatives did the team consider, and what led to the chosen timeout and retention limits?
