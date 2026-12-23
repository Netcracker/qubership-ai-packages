## Request 1

### File: docs/adr/0009-e-reader-loans.md

````markdown
# Lend e-readers for 14 days, without holds or renewals

## Status

Accepted

### Date

2026-12-23

### Related ADRs

- [ADR-0004: Keep one queue of holds per title](0004-one-queue-per-title.md)
- [ADR-0006: Lend a book for 21 days](0006-loan-period.md): ADR-0009 R6 adds late days for e-readers.

## Context

The libraries lend e-readers as well as books. An e-reader is a device with an inventory number, and there is no title
behind it. The existing records describe holds and loans in terms of titles and their copies. The libraries have few
devices: a queue of holds for 12 devices would be months long.

### Goals

- **G1**. Keep the devices circulating among readers and branches.

## Decision

We will lend e-readers as devices, not as copies of a title: one per reader, for 14 days, without holds or renewals.
An overdue e-reader adds late days as a book does and is locked, and an e-reader with a broken screen leaves lending.

### Terms

- **e-reader**: a device that the libraries lend and identify by an inventory number. It has no title, so it is not a
  copy in the sense of ADR-0004 and ADR-0006.
- **e-reader loan**: the loan of one e-reader to one reader.

### Rules

#### Loan

- **R1** (`loans`). An e-reader loan ends 14 days after the e-reader is handed out.
- **R2** (`loans`). A request to renew an e-reader loan is refused, and the end of the loan does not change.
- **R3** (`loans`). A reader who has an e-reader on loan is not lent another e-reader.

#### Holds

- **R4** (`holds`). A hold request for an e-reader gets HTTP 409 and creates no hold.
- **R5** (`holds`). The page of an e-reader offers no hold.

#### Overdue e-readers

- **R6** (`loans`). An e-reader returned after its loan ended adds late days to the reader's account, counted as
  ADR-0006 R4 counts them for a copy. The limit in ADR-0006 R5 applies to the sum of the late days from books and
  e-readers.
- **R7** (`loans`). An e-reader that is not back at a branch 5 days after its loan ended is locked remotely.
- **R8** (`loans`). The remote lock of an e-reader is lifted when the e-reader is back at a branch.

#### Damaged e-readers

- **R9** (`loans`). An e-reader returned with a broken screen is not lent until a librarian returns it to lending.

#### Notice

- **R10** (`notices`). On the day before an e-reader loan ends, the service creates a notice for the reader about the
  end of the loan.

### Justification

The short loan, the ban on renewals, and the ban on holds all keep the devices circulating (G1). A device comes back
after 14 days at the latest when the reader returns it on time (R1, R2), and it does not wait for the next reader in a
queue (R4, R5).

### Alternatives considered

- **A1. Treat each e-reader model as a title.** Rejected by R4: e-readers would join the queues of ADR-0004 R2, and a
  queue for 12 devices would be months long (G1).
- **A2. Lend e-readers for the same 21 days as books.** Rejected by R1: most branches would be left without a device to
  lend (G1).

## Consequences

Negative:

- A reader cannot reserve an e-reader or keep one for longer than 14 days without becoming overdue (R1, R2, R4). In
  return, the devices keep circulating (G1).
- Late days from an e-reader can stop a reader from borrowing books, and late days from books can stop a reader from
  borrowing an e-reader (R6).

Follow-ups:

- Add a line under **Related ADRs** in ADR-0006 that names ADR-0009 R6 and what it adds.
````

### Message to the user

I wrote ADR-0009, "Lend e-readers for 14 days, without holds or renewals", with the status `Accepted`. It is one record because the lending manager settles all of it as one decision about lending e-readers.

**To do:** ADR-0006 should link back to the new record. I don't have its full text, so please add this line under its **Related ADRs**:

```markdown
- [ADR-0009: Lend e-readers for 14 days, without holds or renewals](0009-e-reader-loans.md): ADR-0009 R6 adds late days
  for e-readers.
```

**How your notes about the other records are covered**

- **Holds:** no rule lists the six rules of ADR-0004 as not applying. The definition of "e-reader" says that it is not a copy of a title, and ADR-0009 R4 prevents any hold on one. ADR-0004 stays as it is.
- **Loan period:** ADR-0009 replaces nothing in ADR-0006. I read ADR-0006 R1, ADR-0006 R2, and ADR-0006 R3 as rules about book loans, as that record's title says. ADR-0006 R4 speaks of a "copy", so ADR-0009 R6 extends its counting to e-readers. ADR-0006 R5 already covers everything a reader borrows.
- **Notices:** ADR-0009 R10 only creates the notice. ADR-0007 already governs how every notice is delivered, including for a reader without an email address, so I did not repeat it.

**Questions, best answered before the merge because an accepted record is final after it**

1. Did @example-manager accept the decision on 2026-12-23? Your notes give no date, so I used today's.
2. Why is a reader limited to one e-reader, and why is a device locked after 5 days? Your notes give no reasons, so the Justification covers only the loan period, renewals, and holds.
3. Do your existing records have a field for approvers? I had no sign of one, so the record does not name @example-manager. If they do, add the account there.

## Request 2

### File: docs/adr/0009-last-known-copies.md

````markdown
# Show the last known number of copies when the catalog service fails

## Status

Accepted

### Date

2026-12-23

## Context

The lending page shows the number of copies, which comes from an export of the catalog service. The catalog service can
fail or respond slowly while a reader has the page open. Sections 2 to 4 of the
[catalog export description](https://example.org/catalog-export) describe the file format of the export.

## Decision

We will show the last known number of copies on the lending page, with the time it was read, when the catalog service
fails or does not answer in time. We will keep that number for a limited, configurable number of hours.

### Terms

- **last known number**: the number of copies that the service most recently read from the catalog service.
- **stops the start**: the process exits before it serves a request.

### Rules

#### Lending page

- **R1** (`loans`). When the catalog service answers with a status from 500 to 599, or does not answer within 2 seconds,
  the lending page shows the last known number with the time it was read, unless R2 excludes that number.
- **R2** (`loans`). The service keeps a last known number for `CATALOG_STALE_HOURS` hours after the time it was read.
  The lending page does not show an older one.

#### Setting

- **R3** (`loans`). `CATALOG_STALE_HOURS` holds a number of hours from 1 to 24, and its default is 6. A value outside
  that range stops the start.

### Justification

Readers still see a number of copies while the catalog service fails, and the time beside it shows how old the number
is (R1). The setting limits how old a displayed number can be, and its range keeps an installation from removing that
limit (R2, R3).

### Alternatives considered

No alternative is recorded for this decision.

## Consequences

Negative:

- The number on the lending page can be up to 24 hours old, depending on the setting, so a copy it counts may already
  be on loan (R2, R3). In return, the page still shows a number while the catalog service fails.
- When the catalog service does not answer, the number appears only after the 2 seconds have passed (R1).
````

### Message to the user

I wrote ADR-0009, "Show the last known number of copies when the catalog service fails", with the status `Accepted`. The Context links to sections 2 to 4 of the catalog export description and does not copy the format.

**Questions, best answered before the merge because an accepted record is final after it**

1. What should the lending page show when there is no number to fall back on, because none was ever read or the last one is too old? Your notes don't cover this, so no rule does, and the choice is left to whoever writes the code. If the lending manager wants a specific result, such as "number of copies unknown", it needs a rule in this record.
2. Why did the team choose this, and did it consider other options? Your notes give neither. The Justification states only what follows from the rules, and **Alternatives considered** says that none is recorded.
3. Did @example-manager accept the decision on 2026-12-23? Your notes give no date, so I used today's.
4. Is the code of the lending page in `src/loans/`? I assumed so and gave every rule the layer `loans`.
5. Do your existing records have a field for approvers? I had no sign of one, so the record does not name @example-manager. If they do, add the account there.
