## Request 1

### File: docs/adr/0009-e-reader-lending.md

````markdown
# Lend e-readers under a device-specific lending policy

## Status

Proposed

### Related ADRs

- [ADR-0004: Keep one queue of holds per title](0004-one-queue-per-title.md)
- [ADR-0006: Lend a book for 21 days](0006-loan-period.md): ADR-0009 R2 and
  ADR-0009 R3 add loan terms for e-readers. ADR-0009 R10 extends the late-day
  accounting of ADR-0006 R4 and the borrowing restriction of ADR-0006 R5 to
  e-readers.
- [ADR-0007: Send notices by email](0007-notices-by-email.md)

## Context

The libraries lend e-readers in addition to books. Branches have a limited
supply of devices.

### Goals

- **G1**. Keep e-readers circulating so that branches have devices available
  to lend.

## Decision

We will lend e-readers as individual devices under lending and return rules
specific to e-readers.

### Terms

- **E-reader**: an electronic reading device that a branch lends.
- **Outstanding e-reader loan**: a loan of an e-reader from the time the
  reader receives the device until a branch receives it back, including
  time after the loan ends.

### Rules

#### Device identification

- **R1** (`loans`). The lending service identifies each e-reader by its
  inventory number. An e-reader has no associated title.

#### Loan terms

- **R2** (`loans`). An e-reader loan ends 14 days after the reader receives
  the device.
- **R3** (`loans`). The lending service rejects every request to renew an
  e-reader loan.

#### Holds

- **R4** (`loans`). The e-reader page offers no action to place a hold.
- **R5** (`holds`). The service rejects every request to place a hold on
  an e-reader with HTTP 409.

#### Device condition

- **R6** (`loans`). The lending service remotely locks an e-reader when
  its outstanding loan is 5 days overdue.
- **R7** (`loans`). The lending service lifts an e-reader's remote lock
  when the device is returned to a branch.
- **R8** (`loans`). The lending service takes an e-reader returned with a
  broken screen out of lending until a librarian returns it to lending.

#### Reader accounts

- **R9** (`loans`). A reader has at most one outstanding e-reader loan
  at a time.
- **R10** (`loans`). The lending service adds late days from overdue
  e-reader returns to the same account total as late days from book
  returns, using the late-day calculation of ADR-0006 R4. The borrowing
  restriction of ADR-0006 R5 uses that total.

#### Notices

- **R11** (`notices`). The notices service issues a notice to the reader
  the day before an e-reader loan ends. The notice follows the recipient
  address rule of ADR-0007 R1, the retry policy of ADR-0007 R2, and the
  handling of accounts without an email address in ADR-0007 R3.

### Justification

Short loans without renewals allow more readers to use each device
(R2, R3). Preventing holds avoids long queues for a limited supply of
devices (R4, R5). Both choices serve G1.

### Alternatives considered

- **A1. Treat each e-reader model as a title.** Rejected by ADR-0009 R1,
  ADR-0009 R4, and ADR-0009 R5. The title queues governed by ADR-0004 R2
  would leave readers waiting months for a pool of 12 devices (G1).
- **A2. Lend e-readers for 21 days.** Rejected by R2. The team expected
  most branches to run out of devices to lend under this loan period
  (G1).

## Consequences

Negative:

- Readers who need a device for longer than the loan period cannot rely
  on uninterrupted access (R2, R3).
- Readers who need a device at a particular time cannot reserve one in
  advance (R4, R5).

Both costs serve the goal of keeping devices available for lending (G1).

## Open points

- **O1.** Does @example-manager approve a companion ADR that preserves the
  book loan rules of ADR-0006 R1, ADR-0006 R2, and ADR-0006 R3 with explicit
  book-only scope? The companion record and this record must be accepted
  together to settle the precedence of ADR-0009 R2 and ADR-0009 R3.
````

### Message to the user

The e-reader policy is approved by @example-manager. ADR-0009 remains `Proposed` pending a companion ADR that preserves the existing book loan policy.

ADR-0006 R1 conflicts with the new loan period. I propose giving the first three rules of ADR-0006 explicit book-only scope in the companion record and accepting both records together.

The absence of a title and the prohibition on holds already exclude e-readers from the cases governed by ADR-0004.

May I draft the companion ADR, “Keep the existing loan terms for books”?

## Request 2

### File: docs/adr/0009-catalog-copy-count-fallback.md

````markdown
# Display the last known copy count when the catalog service fails

## Status

Accepted

### Date

2026-12-23

## Context

The lending page obtains copy counts from the catalog service. Sections
2–4 of the [catalog export specification](https://example.org/catalog-export)
describe the format of the export that supplies these counts.

## Decision

We will display the last known copy count during catalog service failures,
subject to a configurable retention period.

### Terms

- **Last known copy count**: the most recent copy count successfully read
  from the catalog service.
- **Stops the start**: the process exits before serving a request. A
  configuration parser meets this requirement by returning an error.

### Rules

#### Fallback

- **R1** (`loans`). When the catalog service returns HTTP 500–599 or fails
  to respond within 2 seconds, the lending page displays the last known
  copy count and its read time, provided the count is still within the
  retention period in R2.

#### Retention

- **R2** (`loans`). The lending service retains the last known copy count
  and its read time for the number of hours specified by
  `CATALOG_STALE_HOURS`, measured from the time the count was read.
- **R3** (`loans`). The `CATALOG_STALE_HOURS` setting accepts values from
  1 to 24 inclusive and defaults to 6. A value outside this range stops
  the start.

### Justification

The fallback preserves access to copy counts during catalog service
failures (R1). Displaying the read time lets readers assess the age of
the count, and the retention period limits that age (R1, R2).

### Alternatives considered

None recorded.

## Consequences

Negative:

- During a catalog service failure, the displayed count may differ from
  the number of copies available for lending (R1).
````

### Message to the user

ADR-0009 records the accepted catalog fallback policy and references the catalog export specification.

I used December 23, 2026, as the acceptance date based on @example-manager's reported approval.
