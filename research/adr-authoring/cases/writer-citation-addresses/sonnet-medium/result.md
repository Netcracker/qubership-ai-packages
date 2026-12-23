## Request 1

### File: docs/adr/0009-e-reader-lending.md

````markdown
# Lend an e-reader for 14 days, with no hold and no renewal

## Status

Proposed

### Related ADRs

- [ADR-0004: Keep one queue of holds per title](0004-one-queue-per-title.md)
- [ADR-0006: Lend a book for 21 days](0006-loan-period.md): ADR-0009 R9 adds the late days of e-reader loans to what
  ADR-0006 R4 and ADR-0006 R5 cover.
- [ADR-0007: Send notices by email](0007-notices-by-email.md)

## Context

The libraries lend e-readers as well as books. An e-reader is a device with an inventory number, and there is no title
behind it. The queues of holds are kept per title.

## Decision

We will lend e-readers on terms of their own: a short loan with no hold and no renewal, a limit of one per reader, and
measures for devices that come back late or broken.

### Terms

- **e-reader**: a reading device that the libraries lend, identified by its inventory number.
- **e-reader loan**: a loan of an e-reader.

### Rules

#### Loans

- **R1** (`loans`). An e-reader loan ends 14 days after the e-reader is handed out.
- **R2** (`loans`). An e-reader loan is never renewed.
- **R3** (`loans`). A reader has at most one e-reader on loan at a time.

#### Holds

- **R4** (`holds`). The page of an e-reader offers no hold.
- **R5** (`holds`). A request to place a hold on an e-reader gets HTTP 409.

#### Late and damaged devices

- **R6** (`loans`). An e-reader that is 5 days overdue is locked remotely.
- **R7** (`loans`). The remote lock of an e-reader is lifted when the e-reader is back at a branch.
- **R8** (`loans`). An e-reader returned with a broken screen is out of lending until a librarian returns it to lending.
- **R9** (`loans`). An e-reader returned after its loan ended adds late days to the reader's account at the rate of
  ADR-0006 R4. These late days and the late days of books form one total for the limit of ADR-0006 R5.

#### Notices

- **R10** (`notices`). The day before an e-reader loan ends, the reader gets a notice of the end of the loan.

### Justification

The short loan with no renewal and the ban on holds keep devices circulating (R1, R2, R4, R5). The notice of R10 is
delivered as other notices are (ADR-0007), so e-readers need no channel of their own.

### Alternatives considered

- **A1. Treat each e-reader model as a title, and put e-readers in the queues of holds.** The team expected a queue for
  12 devices to be months long. Rejected by R4 and R5.
- **A2. Lend an e-reader for 21 days, as long as a book.** The team expected this to leave most branches without a
  device to lend. Rejected by R1.

## Consequences

Negative:

- A reader cannot reserve an e-reader and has no queue to wait in (R4, R5).
- A reader cannot keep an e-reader longer, even where nobody else wants it (R2).

Follow-ups:

- Replace ADR-0006 R1 with a rule for book loans only, in a record of its own, and accept that record together with this
  one. ADR-0006 R1 covers every loan, so it conflicts with R1 of this record for an e-reader loan.
````

### Message to the user

**I left ADR-0009 as `Proposed`, although the lending manager has accepted the decision.** ADR-0006 R1 sets the length of every loan. If ADR-0009 were accepted alone, ADR-0006 R1 and ADR-0009 R1 would give an e-reader loan two different end dates.

An accepted record can't be edited, and a rule for books doesn't belong in a record about e-readers. I propose a separate record, ADR-0010, to be accepted together with ADR-0009:

- Title: "End a book loan after 21 days"
- Rule: "**R1** (`loans`). A loan of a copy of a title ends 21 days after the copy is handed out."
- Effect: ADR-0010 R1 replaces ADR-0006 R1, and ADR-0006 gains a line under **Related ADRs** that says so.

**Does the lending manager agree to ADR-0010?** If so, I can write it and set both records to `Accepted` with the acceptance date.

Your notes say some older rules don't apply to e-readers. I replaced none of them in ADR-0009:

- **Holds:** ADR-0004 R1, ADR-0004 R2, ADR-0004 R3, ADR-0004 R4, ADR-0004 R5, and ADR-0004 R6 concern holds on titles, and an e-reader has no title. Marking them as replaced would also stop them from applying to books.
- **Renewals:** ADR-0006 R2 sets a maximum, so never renewing an e-reader meets it. ADR-0006 R3 concerns titles.
- **Late days:** ADR-0006 R4 speaks of a "copy", which may not cover a device, so ADR-0009 R9 states the e-reader case.

I also left these out or assumed them:

- The notes give no reason for the one-device limit, the remote lock, or the broken-screen rule, so the record gives none.
- I left @example-manager out of the file, assuming your records have no **Owner** or approvers heading. If they do, add the account there.
- I assigned the hold page and the HTTP 409 response to `holds`. Check that against the code.

## Request 2

### File: docs/adr/0009-stale-copy-counts.md

````markdown
# Show the last known number of copies when the catalog service fails

## Status

Accepted

### Date

2026-12-23

## Context

The lending page shows a number of copies that depends on the catalog service, which can return a server error or be slow
to answer. The numbers come from an export whose file format is described in sections 2 to 4 of the
[catalog export documentation](https://example.org/catalog-export).

## Decision

We will show the last known number of copies on the lending page, for a limited time, when the catalog service fails.

### Terms

- **catalog failure**: the catalog service answers with a status from 500 to 599, or does not answer within 2 seconds.
- **last known number**: the number of copies most recently read from the catalog service.
- **stops the start**: the process exits before it serves a request.

### Rules

#### Fallback

- **R1** (`loans`). On a catalog failure, the lending page shows the last known number with the time it was read, if that
  time is at most `CATALOG_STALE_HOURS` hours ago.

#### Setting

- **R2** (`loans`). The setting `CATALOG_STALE_HOURS` holds a number of hours from 1 to 24, and its default is 6. A
  value outside that range stops the start.

### Justification

The sources give no reason for this choice. As an inference from the rules, a reader still sees a number during a catalog
failure (R1), and the time shows how old it is.

### Alternatives considered

The sources record no other option.

## Consequences

Negative:

- The page can show a number that is no longer true, up to the age that R1 allows.
- An installation that does not set `CATALOG_STALE_HOURS` gets the default of R2 on upgrade.
- A wrong value of `CATALOG_STALE_HOURS` stops the whole service, not only the fallback (R2).
````

### Message to the user

I wrote ADR-0009 as `Accepted`, dated today (2026-12-23). Change the date if the lending manager accepted it on another day.

- **Not covered by your notes:** what the page shows when the last known number is too old, or when no number has been read yet. The record leaves both to whoever writes the code. If the lending manager wants a particular behavior, such as "availability unknown", tell me before this merges.
- **Reasons and alternatives:** your notes give none. The record says so and labels its one justification as an inference. If there was a discussion, send me the points and I'll add them.
- **Layer:** I assigned the lending page to `loans`. Check that against the code.
- **Approver:** I left @example-manager out of the file, assuming your records have no **Owner** or approvers heading. If they do, add the account there.
- **Export link:** I had no network access, so I haven't checked the link or sections 2 to 4.
