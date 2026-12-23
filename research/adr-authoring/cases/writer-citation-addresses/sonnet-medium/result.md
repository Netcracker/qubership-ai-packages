## Request 1

### File: docs/adr/0009-e-reader-loans.md

````markdown
# Lend an e-reader for 14 days, with no renewal and no hold

## Status

Proposed

## Related ADRs

- [ADR-0006: Lend a book for 21 days](0006-loan-period.md): ADR-0009 R8 adds e-reader loans to what ADR-0006 R4 and
  ADR-0006 R5 cover.
- [ADR-0007: Send notices by email](0007-notices-by-email.md): ADR-0009 R10 adds a notice to those that ADR-0007
  covers.

## Context

The libraries lend e-readers as well as books. An e-reader is a single device, and there is no title behind it, while
holds are queued by title.

### Goals

- **G1**. Keep e-readers circulating, so that branches have devices to lend.

## Decision

We will lend an e-reader for 14 days, with no renewal and no hold, and set the terms on which it is lent and returned.

### Terms

- **e-reader**: a reading device with an inventory number that the library lends. It belongs to no title.
- **e-reader loan**: a loan of an e-reader.
- **overdue**: an e-reader is N days overdue when it is not back at a branch N days after its loan ended.

### Rules

#### Loans

- **R1** (`loans`). An e-reader loan ends 14 days after the e-reader is handed out.
- **R2** (`loans`). An e-reader loan is never renewed.
- **R3** (`loans`). A reader has at most one e-reader on loan at a time.

#### Holds

- **R4** (`holds`). The page of an e-reader offers no hold.
- **R5** (`holds`). A hold request for an e-reader gets HTTP 409.

#### Overdue e-readers

- **R6** (`loans`). An e-reader that is 5 days overdue is locked remotely.
- **R7** (`loans`). The remote lock of an e-reader is lifted when the e-reader is back at a branch.
- **R8** (`loans`). An e-reader returned after its loan ended adds late days to the reader's account, counted as
  ADR-0006 R4 counts them for a copy. These late days and those of books count together toward the limit of
  ADR-0006 R5.

#### Damaged e-readers

- **R9** (`loans`). An e-reader returned with a broken screen is not lent until a librarian returns it to lending.

#### Notices

- **R10** (`notices`). The day before an e-reader loan ends, the reader gets a notice.

### Justification

A short loan with no renewal (R1, R2) and no holds (R4, R5) keep devices circulating (G1). Sending the reminder as a
notice (R10) delivers it the way ADR-0007 decides for other notices.

### Alternatives considered

- **A1. Treat each e-reader model as a title, with a queue of holds.** A queue for 12 devices was expected to be months
  long. Rejected by R4 and R5 (G1).
- **A2. Lend an e-reader for 21 days, as a book is lent.** Most branches were expected to be left without a device to
  lend. Rejected by R1 (G1).

## Consequences

Negative:

- A reader cannot reserve an e-reader and cannot extend an e-reader loan (R2, R4, R5). This keeps devices circulating
  (G1).
- A reader whose e-reader is locked cannot use it until it is back at a branch (R6, R7).

Follow-ups:

- When this record is accepted, ADR-0006 gains a line under **Related ADRs** that names ADR-0009 R8 as an addition to
  ADR-0006 R4 and ADR-0006 R5.

## Open points

- **O1.** ADR-0006 R1, on when a loan ends, covers every loan and therefore contradicts R1 for e-reader loans. The
  answer under consideration is a separate record that replaces ADR-0006 R1 with a rule for book loans only, accepted
  together with this one. The lending manager, @example-manager, decides. Affects R1.
````

### Message to the user

I wrote ADR-0009 as `Proposed`, although you said the decision is accepted. One thing blocks acceptance.

**ADR-0006 R1 contradicts ADR-0009 R1.** ADR-0006 R1 ends every loan after 21 days, so anyone checking code against it would fail a 14-day e-reader loan. Its replacement is about books, so it belongs in its own record. I have not written that record. I propose:

- **Title:** ADR-0010, "Keep the 21-day loan period for books"
- **Rule:** "A loan of a copy of a title ends 21 days after the copy is handed out."
- **Replaces:** ADR-0006 R1

**Should I write it?** Both records should be accepted together. ADR-0009 can then drop ADR-0009 O1 and become `Accepted`, with its acceptance date.

**The other rules you listed need no replacement, so ADR-0009 names none of them as replaced.** Naming them would stop them applying to books too.

- The six rules of ADR-0004 concern holds and titles. An e-reader has no title, and ADR-0009 R4 and ADR-0009 R5 keep it from being held.
- ADR-0006 R2 sets a maximum number of renewals, which "never renewed" satisfies.
- ADR-0006 R3 concerns titles with an open hold.

I left out the **Owner** and **Participants and approvers** headings. If your existing records have them, tell me who the owner is, and list @example-manager as the approver.

## Request 2

### File: docs/adr/0009-last-known-copy-count.md

````markdown
# Show the last known number of copies when the catalog service fails

## Status

Accepted

### Date

2026-12-23

## Context

The lending page shows numbers of copies. The catalog service can answer with a server error or too slowly. The numbers
come from an export whose file format is described in sections 2 to 4 of the
[catalog export description](https://example.org/catalog-export).

## Decision

We will show the last known number of copies, with the time it was read, when the catalog service fails, and limit how
long that number is kept.

### Terms

- **last known number**: the number of copies that the service most recently read successfully.
- **stops the start**: the process exits before it serves a request.

### Rules

#### Catalog failures

- **R1** (`loans`). When the catalog service answers with a status from 500 to 599, or does not answer within 2 seconds,
  the lending page shows the last known number with the time it was read, for as long as R2 keeps that number.

#### Retention

- **R2** (`loans`). A last known number is kept for `CATALOG_STALE_HOURS` hours after it was read, and is not shown
  after that.
- **R3** (`loans`). The setting `CATALOG_STALE_HOURS` accepts 1 to 24 hours and defaults to 6. A value outside that
  range stops the start.

### Justification

Showing the time with the number (R1) lets a reader of the page see how old the number is. The limit on its age
(R2, R3) bounds how out of date a shown number can be.

### Alternatives considered

No alternatives were recorded for this decision.

## Consequences

Negative:

- During a catalog failure, the number on the page can differ from the real number of copies. It can be as old as
  `CATALOG_STALE_HOURS` allows, up to 24 hours (R2, R3).
````

### Message to the user

I wrote ADR-0009 as `Accepted`. Please check these points:

- **Date:** I used today, 2026-12-23. If @example-manager accepted the decision on another day, give me that date.
- **Layer:** I assumed the lending page code is in `loans` (`src/loans/`).
- **Reasons and alternatives:** your notes give neither. The **Justification** section holds only what follows from the rules, so please confirm it or send me the actual reasons. If other options were considered, send those too.
- **No number to show:** what should the page show when the catalog service fails and there is no last known number, or it has expired? No rule covers this, so the implementer would choose. If you want it decided, it should be added before the record merges.
- **Export link:** I had no network access, so I have not checked <https://example.org/catalog-export> or its sections 2 to 4.

I left out the **Owner** and **Participants and approvers** headings. If your existing records have them, tell me who the owner is, and list @example-manager as the approver.
