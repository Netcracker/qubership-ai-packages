## Request 1

### File: docs/adr/0009-e-reader-loans.md

````markdown
# Lend e-readers on short loans, without holds or renewals

## Status

Proposed

### Related ADRs

- [ADR-0004: Keep one queue of holds per title](0004-one-queue-per-title.md): this record adds ADR-0009 R4 and
  ADR-0009 R5 to it.
- [ADR-0006: Lend a book for 21 days](0006-loan-period.md): this record adds ADR-0009 R1, ADR-0009 R2, ADR-0009 R3,
  ADR-0009 R6, ADR-0009 R7, and ADR-0009 R8 to it.
- [ADR-0007: Send notices by email](0007-notices-by-email.md): this record adds ADR-0009 R9 to it.

## Context

The libraries lend e-readers as well as books. An e-reader has an inventory number and no title behind it, while holds
are queued by title. There are few devices to go around.

### Goals

- **G1**. Keep e-readers circulating.

### Premises

- **P1** (R6). An e-reader applies a remote lock and keeps it until the lock is lifted. No source is recorded yet. If a
  device does not apply or keep the lock, for example while it is offline or after a reset, an overdue e-reader stays
  usable.

## Decision

We will lend e-readers on terms of their own: a short loan of one device per reader, with no hold and no renewal, a
remote lock for an overdue device, and no lending of a device with a broken screen until a librarian returns it.

### Terms

- **e-reader**: a reading device with an inventory number that the library lends.
- **e-reader loan**: a loan of an e-reader.

### Rules

#### Loans

- **R1** (`loans`). An e-reader loan ends 14 days after the e-reader is handed out.
- **R2** (`loans`). An e-reader loan is never renewed.
- **R3** (`loans`). A reader has at most one e-reader on loan at a time.

#### Holds

- **R4** (`holds`). The page of an e-reader offers no hold.
- **R5** (`holds`). A hold request for an e-reader gets HTTP 409.

#### Overdue and damaged devices

- **R6** (`loans`). An e-reader that is not back at a branch 5 days after its loan ended is locked remotely.
- **R7** (`loans`). The remote lock of an e-reader is lifted when the e-reader is back at a branch.
- **R8** (`loans`). An e-reader returned with a broken screen is not lent until a librarian returns it to lending.

#### Notices

- **R9** (`notices`). On the day before an e-reader loan ends, the reader gets a notice about it.

### Justification

The ban on holds and the short loan with no renewal both keep devices circulating (R1, R2, R4, R5, G1).

The late days of ADR-0006 R4 and the borrowing limit of ADR-0006 R5 apply to e-reader loans as they do to book loans.
A reader's late days from both count towards one limit.

### Alternatives considered

- **A1. Treat each e-reader model as a title.** E-readers would join the queues of holds, and the team expected a queue
  for 12 devices to be months long (G1). Rejected by R4 and R5.
- **A2. Lend e-readers for 21 days, as books are lent.** The team expected this to leave most branches without a device
  to lend (G1). Rejected by R1.

## Consequences

Negative:

- A reader cannot reserve an e-reader (R4, R5) or keep one longer by renewing the loan (R2). This keeps devices
  circulating (G1).

Follow-ups:

- When this record is accepted, add a line under **Related ADRs** in ADR-0004, ADR-0006, and ADR-0007 that names the
  rules this record adds to each.

## Open points

- **O1.** ADR-0006 R1 and ADR-0006 R2 also cover e-reader loans, where they contradict R1 and R2. The proposed answer is
  a separate record that replaces ADR-0006 R1 and ADR-0006 R2 with the same terms for book loans only, accepted together
  with this record. @example-manager decides. Affects R1 and R2.
- **O2.** Do the e-readers in lending apply and keep a remote lock (P1)? Vendor documentation or a recorded test on the
  models in lending resolves it. @example-manager names who verifies it. Affects R6.
````

### Message to the user

I set ADR-0009 to `Proposed`, not `Accepted`, although the decision is approved. Two open points block acceptance.

**1. The 21-day rules need a companion record.** ADR-0006 R4 applies to e-readers, so "loan" in that record covers e-reader loans. That means ADR-0006 R1 and ADR-0006 R2 contradict ADR-0009 R1 and ADR-0009 R2. Marking the old rules as replaced by ADR-0009 alone would leave books with no loan length or renewal limit.

Should I write ADR-0010, "Keep the 21-day loan and two renewals for books", to be accepted together with ADR-0009? Its rules would be:

- **R1** (`loans`). A loan of a book ends 21 days after the copy is handed out.
- **R2** (`loans`). A reader renews a loan of a book at most twice, each time for 21 days.

ADR-0010 R1 would replace ADR-0006 R1, and ADR-0010 R2 would replace ADR-0006 R2.

**2. The remote lock is unverified.** What shows that the devices apply and keep it, including when offline or after a reset, and who can check?

**Rules I did not mark as replaced.** ADR-0004 R1, ADR-0004 R2, ADR-0004 R3, ADR-0004 R4, ADR-0004 R5, ADR-0004 R6, and ADR-0006 R3 depend on a title or a hold, and an e-reader has neither. They need no exception, and marking them as replaced would switch them off for books too.

**Wording to check.** ADR-0006 R4 speaks of a "copy". Following your notes, I read it as including an e-reader and added no duplicate rule.

## Request 2

### File: docs/adr/0009-last-known-copy-count.md

````markdown
# Show the last known number of copies while the catalog service fails

## Status

Accepted

### Date

2026-12-24

## Context

The lending page shows a number of copies that depends on the catalog service, which can answer with a server error or
too slowly. The numbers come from a catalog export. Its file format is described in sections 2 to 4 of the
[catalog export documentation](https://example.org/catalog-export).

## Decision

We will show the last known number of copies, with the time it was read, while the catalog service fails, up to a
configurable age.

### Terms

- **catalog failure**: the catalog service answers with a status from 500 to 599, or does not answer within 2 seconds.
- **last known number**: the number of copies most recently read from the catalog service.
- **stops the start**: the process exits before it serves a request.

### Rules

#### Fallback

- **R1** (`loans`). On a catalog failure, the lending page shows the last known number with the time it was read, where
  that time is at most `CATALOG_STALE_HOURS` hours ago. The page does not show an older number.

#### Configuration

- **R2** (`loans`). The setting `CATALOG_STALE_HOURS` holds a number of hours from 1 to 24, and is 6 where it is not
  set. A value outside that range stops the start.

## Consequences

Negative:

- During a catalog failure, the page can show a number of copies that is out of date by up to `CATALOG_STALE_HOURS`
  hours (R1).
- An existing installation that does not set `CATALOG_STALE_HOURS` shows numbers up to 6 hours old after the upgrade
  (R2).
````

### Message to the user

I marked ADR-0009 `Accepted` and dated it 2026-12-24, today. Change the date if @example-manager accepted it earlier.

- **What should the page show when there is no usable number?** This happens when the last known number is too old, or none was ever read. Your notes don't say, so ADR-0009 R1 only rules out showing an old number, and the rest is the implementer's choice. If you want a specific message or behavior, it can be added before the record merges.
- **Layer:** I tagged both rules `loans`, assuming the lending page lives in `src/loans/`.
- **Export format:** the record links to sections 2 to 4 as you asked. I had no network access, so I have not checked the link or its contents.
- **Reasons and alternatives:** your notes give none, so the record has no justification or alternatives section. If the team weighed another option, such as hiding the number during a failure, send it to me with the reason it lost.
