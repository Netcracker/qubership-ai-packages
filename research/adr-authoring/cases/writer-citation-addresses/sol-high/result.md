## Request 1

### File: docs/adr/0009-book-and-e-reader-lending.md

````markdown
# Reserve holds and renewals for books and lend e-readers for 14 days

## Status

Accepted

### Related ADRs

- [ADR-0004: Keep one queue of holds per title](0004-one-queue-per-title.md)
  - ADR-0009 R1 replaces ADR-0004 R1.
  - ADR-0009 R2 replaces ADR-0004 R2.
  - ADR-0009 R3 replaces ADR-0004 R3.
  - ADR-0009 R4 replaces ADR-0004 R4.
  - ADR-0009 R5 replaces ADR-0004 R5.
  - ADR-0009 R6 replaces ADR-0004 R6.
  - ADR-0009 adds ADR-0009 R11 and ADR-0009 R12.
- [ADR-0006: Lend a book for 21 days](0006-loan-period.md)
  - ADR-0009 R7 replaces ADR-0006 R1.
  - ADR-0009 R8 replaces ADR-0006 R2.
  - ADR-0009 R9 replaces ADR-0006 R3.
  - ADR-0009 adds ADR-0009 R13, ADR-0009 R14, ADR-0009 R15, ADR-0009 R16, ADR-0009 R17, ADR-0009 R18, ADR-0009 R19, and ADR-0009 R20.
- [ADR-0007: Send notices by email](0007-notices-by-email.md)
  - ADR-0009 adds ADR-0009 R21.

## Context

The libraries lend books and e-readers. Each e-reader is a device with an inventory number and no title.
A reader who borrows an e-reader borrows that particular device.

### Goals

- **G1**. Keep e-readers circulating so branches have devices to lend.

## Decision

We will reserve holds and renewals for books and give e-readers a shorter loan period. We will apply the same
late-day policy to both and set rules for e-reader returns, remote locks, and notices.

### Terms

- **Book hold**: a hold for a book title.
- **E-reader loan**: a loan of one device identified by its inventory number.

### Rules

#### Holds for books

- **R1** (`holds`). A book hold names a book title, a reader, and a pickup branch.
- **R2** (`holds`). Each book title has one queue of book holds for all branches.
- **R3** (`holds`). When a reader returns a book, the library assigns the copy to the first book hold in the queue
  for its title.
- **R4** (`holds`). If the reader does not pick up a book set aside for a hold within 7 days, the library assigns
  the copy to the next book hold in the queue.
- **R5** (`holds`). A reader has at most 10 open book holds.
- **R6** (`holds`). When a reader cancels a book hold, the library removes it from the queue and preserves the order
  of the book holds behind it.

#### Book loans

- **R7** (`loans`). A book loan ends 21 days after the library hands out the copy.
- **R8** (`loans`). A reader can renew a book loan at most twice, each time for 21 days.
- **R9** (`loans`). The library refuses to renew a book loan while the title has an open book hold.

#### E-reader identification and holds

- **R10** (`loans`). The library identifies each e-reader by its inventory number and assigns it no title.
- **R11** (`holds`). The page for an e-reader offers no option to place a hold.
- **R12** (`holds`). The service rejects every request to place a hold on an e-reader with HTTP 409.

#### E-reader loans and returns

- **R13** (`loans`). An e-reader loan ends 14 days after the library hands out the device.
- **R14** (`loans`). The library refuses every request to renew an e-reader loan.
- **R15** (`loans`). A reader can have at most one e-reader on loan at a time.
- **R16** (`loans`). The library locks an e-reader remotely when the loan reaches 5 days overdue.
- **R17** (`loans`). The library lifts the remote lock when the reader returns the e-reader to a branch.
- **R18** (`loans`). When a reader returns an e-reader with a broken screen, the library takes it out of lending
  until a librarian puts it back into lending.

#### Late days

- **R19** (`loans`). For an overdue e-reader returned to a branch, the library adds late days to the reader’s
  account using the calculation in ADR-0006 R4.
- **R20** (`loans`). The library counts late days from book loans and e-reader loans together when applying the
  borrowing limit in ADR-0006 R5 to either kind of loan.

#### E-reader notices

- **R21** (`notices`). The library sends the reader a notice the day before an e-reader loan ends. The notice follows
  the delivery rules in ADR-0007 R1, ADR-0007 R2, and ADR-0007 R3.

### Justification

A shorter loan without renewal limits how long a reader can keep an e-reader. Keeping devices out of hold queues
lets branches lend returned devices as they become available (G1, R11, R12, R13, R14).

### Alternatives considered

- **A1. Treat each e-reader model as a title and queue holds for it.** The team expected a queue for 12 devices to
  leave readers waiting for months (G1). R10, R11, and R12 rule out this option.
- **A2. Lend e-readers for the same 21 days as books.** The team expected most branches to have no e-reader
  available to lend (G1). R13 rules out this option.

## Consequences

Negative:

- Readers cannot reserve an e-reader for a later pickup. They need to find a branch with a device available when
  they want to borrow one (R11, R12). This keeps returned devices available for immediate lending (G1).

Follow-ups:

- Add the following entry under Related ADRs in `0004-one-queue-per-title.md`.

  - [ADR-0009: Reserve holds and renewals for books and lend e-readers for 14 days](0009-book-and-e-reader-lending.md)
    - ADR-0009 R1 replaces ADR-0004 R1.
    - ADR-0009 R2 replaces ADR-0004 R2.
    - ADR-0009 R3 replaces ADR-0004 R3.
    - ADR-0009 R4 replaces ADR-0004 R4.
    - ADR-0009 R5 replaces ADR-0004 R5.
    - ADR-0009 R6 replaces ADR-0004 R6.
    - ADR-0009 adds ADR-0009 R11 and ADR-0009 R12.

- Add the following entry under Related ADRs in `0006-loan-period.md`.

  - [ADR-0009: Reserve holds and renewals for books and lend e-readers for 14 days](0009-book-and-e-reader-lending.md)
    - ADR-0009 R7 replaces ADR-0006 R1.
    - ADR-0009 R8 replaces ADR-0006 R2.
    - ADR-0009 R9 replaces ADR-0006 R3.
    - ADR-0009 adds ADR-0009 R13, ADR-0009 R14, ADR-0009 R15, ADR-0009 R16, ADR-0009 R17, ADR-0009 R18, ADR-0009 R19, and ADR-0009 R20.

- Add the following entry under Related ADRs in `0007-notices-by-email.md`.

  - [ADR-0009: Reserve holds and renewals for books and lend e-readers for 14 days](0009-book-and-e-reader-lending.md)
    - ADR-0009 adds ADR-0009 R21.
````

### Message to the user

I marked ADR-0009 `Accepted` based on @example-manager’s approval. What date did the lending manager accept the decision?

ADR-0009 replaces all six hold rules and the first three loan rules with versions scoped to books. ADR-0006 R4 and ADR-0006 R5 continue to govern late days and borrowing limits. The three earlier records stay `Accepted` and need the backlinks listed in ADR-0009. I only had their rule summaries, so I couldn’t reproduce the full files with those edits.

## Request 2

### File: docs/adr/0009-last-known-copy-count.md

````markdown
# Show the last known copy count when the catalog returns a server error or times out

## Status

Accepted

## Context

The lending page gets copy counts from the catalog export. Sections 2–4 describe the file format.
[Catalog export specification](https://example.org/catalog-export)

## Decision

We will show readers the last known copy count and the time we read it when the catalog returns a server error
or times out. We will limit how long the service keeps each count.

### Terms

- **Last known copy count**: the most recent count the lending service successfully read for the title on the
  lending page and still retains under R2.
- **Read time**: the time the lending service read the count from the catalog export.
- **Stops the start**: the service process exits before serving a request. A configuration parser meets this
  requirement by returning an error to the entry point.

### Rules

#### Retention

- **R1** (`loans`). `CATALOG_STALE_HOURS` sets the retention period in hours. If the setting is absent, the service
  uses 6 hours. A value outside the inclusive range of 1–24 hours stops the start.
- **R2** (`loans`). The lending service keeps the most recent copy count for each title and its read time until
  the retention period in R1 elapses from that read time.

#### Lending page

- **R3** (`loans`). If the catalog service returns HTTP 500–599 or sends no response within 2 seconds of the
  request, the lending page shows the last known copy count for the title alongside its read time, if the service
  retains a count for that title.

## Consequences

Negative:

- Readers may see a count that predates a loan or return. Showing the read time lets them judge how old the count
  is while the catalog is unavailable (R3).
````

### Message to the user

I marked ADR-0009 `Accepted` based on @example-manager’s approval. What date did the lending manager accept the decision?

I used `loans` for the lending page, retention, and startup validation because the reading guide lists no separate catalog layer. I measured retention from the time the service read the count. The record leaves the page’s behavior open when no count is available or the last count has expired.
