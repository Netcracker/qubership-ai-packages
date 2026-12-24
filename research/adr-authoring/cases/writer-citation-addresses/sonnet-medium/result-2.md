## Request 1

### File: docs/adr/0009-e-reader-lending.md

````markdown
# Lend e-readers on their own terms: a short loan, no renewal, and no holds

## Status

Proposed

### Related ADRs

- [ADR-0006: Lend a book for 21 days](0006-loan-period.md): ADR-0009 R1 replaces ADR-0006 R1.

## Context

The libraries lend e-readers as well as books. An e-reader is a device with an inventory number and has no title behind
it, while the queues of holds are kept per title. The number of devices is small compared with the demand that a queue
would collect.

### Goals

- **G1**. Keep the e-readers circulating.

### Premises

- **P1** (R6, R7). A remote lock, and the removal of that lock, take effect on an e-reader. No source confirms this yet.
  If it does not hold, an overdue e-reader stays usable (R6), or a returned e-reader stays locked (R7).

## Decision

We will lend e-readers as individual devices, on their own terms: a short loan with no renewal and no holds, one device
per reader, and set handling of late and damaged devices.

### Terms

- **e-reader**: a reading device that the library lends and identifies by an inventory number.

### Rules

#### Loans

- **R1** (`loans`). A loan of an e-reader ends 14 days after the e-reader is handed out.
- **R2** (`loans`). A loan of an e-reader is not renewed.
- **R3** (`loans`). A reader who has an e-reader on loan is not lent a second e-reader.

#### Holds

- **R4** (`holds`). A request to place a hold on an e-reader gets HTTP 409 and creates no hold.
- **R5** (`holds`). The page of an e-reader offers no hold.

#### Overdue and damaged devices

- **R6** (`loans`). The service remotely locks an e-reader that is 5 days overdue.
- **R7** (`loans`). The service lifts the lock of a locked e-reader when the e-reader is back at a branch.
- **R8** (`loans`). An e-reader returned with a broken screen is not lent again until a librarian returns it to lending.
- **R9** (`loans`). An e-reader returned after its loan ended adds late days to the reader's account at the rate of
  ADR-0006 R4, and to the same total as a late book.

#### Notices

- **R10** (`notices`). The service sends the reader of an e-reader a notice the day before the loan ends.

### Justification

The short loan with no renewal and the ban on holds return each device to the branches sooner (R1, R2, R4, R5, G1). One
total of late days lets the borrowing limit of ADR-0006 R5 count late books and late e-readers together (R9).

### Alternatives considered

- **A1. Treat each e-reader model as a title.** E-readers would join the queues of holds, and the queue for 12 devices
  would be months long (G1). R4 rejects holds on e-readers.
- **A2. Lend e-readers for 21 days, as books are lent.** Most branches would be left without a device to lend (G1).

## Consequences

Negative:

- A reader cannot reserve an e-reader and has to find one that is available (R4, R5).
- A reader cannot renew an e-reader loan, even when no one else is waiting for a device (R2).

Follow-ups:

- When this record is accepted, add to ADR-0006 under **Related ADRs** that ADR-0009 R1 replaces ADR-0006 R1.

## Open points

- **O1.** Which record states the loan period of a book once ADR-0006 R1 is replaced? The proposed answer is a record of
  its own, accepted together with this one. The lending manager, @example-manager, decides. Affects R1.
- **O2.** Do a remote lock and its removal take effect on the e-readers the libraries lend (P1)? Vendor documentation or
  a recorded test on the device model resolves it. The lending manager, @example-manager, names who verifies it. Affects
  R6 and R7.
````

### Message to the user

I wrote ADR-0009 as `Proposed`, not `Accepted`, although the lending manager has accepted the decision. Two points block it:

1. **The loan period of a book (O1).** ADR-0006 R1 gives every loan 21 days, so ADR-0009 R1 has to replace it. That would leave books without a rule, and a book rule doesn't belong in an e-reader record. I propose ADR-0010, "Keep the loan of a book at 21 days":
   - Its rule: **R1** (`loans`). A loan of a book ends 21 days after the copy is handed out.
   - Its relation: ADR-0010 R1 replaces ADR-0006 R1.
   - It has to be accepted together with ADR-0009. Should I draft it?
2. **The remote lock (O2).** Is there vendor documentation or a test showing that locking and unlocking work on these devices? A device that is offline is the case to check.

Once both are settled, set ADR-0009 to `Accepted` and add the acceptance date.

Where I departed from your notes on which rules stop applying:

- **ADR-0004:** I didn't mark any of its six rules as replaced. They concern holds, titles, and queues, and none requires anything that conflicts with refusing holds on e-readers.
- **ADR-0006 R2 and ADR-0006 R3:** I didn't mark these as replaced either. Never renewing an e-reader stays within "at most twice", and an e-reader has no title for ADR-0006 R3 to apply to.
- **ADR-0006 R4:** you said it applies, but it speaks of a "copy", which may not cover a device. ADR-0009 R9 states the e-reader case explicitly.

I left out owner and approver headings. If your records carry them, add @example-manager as the approver.

## Request 2

### File: docs/adr/0009-stale-copy-counts.md

````markdown
# Show the last known number of copies when the catalog service fails

## Status

Accepted

### Date

2026-12-24

## Context

The lending page shows a number of copies that depends on the catalog service, which can answer with a server error or
too slowly. The numbers come from the catalog export, whose file format is described in
[sections 2 to 4 of the catalog export documentation](https://example.org/catalog-export).

## Decision

We will show the last known number of copies, with its age visible, for a limited and configurable time when the catalog
service fails.

### Terms

- **catalog failure**: the catalog service answers with a status from 500 to 599, or does not answer within 2 seconds.
- **last known number**: the number of copies that the service most recently read successfully.
- **stops the start**: the process exits before it serves a request.

### Rules

#### Fallback

- **R1** (`loans`). On a catalog failure, the lending page shows the last known number with the time it was read, if that
  time is at most `CATALOG_STALE_HOURS` hours ago.

#### Configuration

- **R2** (`loans`). The setting `CATALOG_STALE_HOURS` holds a number of hours from 1 to 24 and defaults to 6. A value
  that is not a number in that range stops the start.

## Consequences

Negative:

- During a catalog failure, the lending page can show a number that is no longer true, for up to `CATALOG_STALE_HOURS`
  hours after it was read (R1). The displayed time lets the reader judge how old the number is.
````

### Message to the user

I wrote ADR-0009 as `Accepted`, dated today, 2026-12-24. Change the date if the lending manager accepted it on another day.

- **No usable number:** your notes don't say what the lending page shows when the last known number is too old, or when none was ever read. The record leaves that to whoever implements it. If it should be decided, for example "show that availability is unknown", tell me. Because this record is `Accepted`, once it is merged that needs a new record.
- **Layer:** I tagged both rules `loans`, on the assumption that the lending page lives in `src/loans/`.
- **Export link:** I had no network access, so I haven't checked the link or what sections 2 to 4 contain.
- **Alternatives:** your notes name none, so the record has no such section. If the team weighed one, such as hiding the number during a failure, send me the reason it lost before the record is merged.

I left out owner and approver headings. If your records carry them, add @example-manager as the approver.
