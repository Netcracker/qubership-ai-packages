## Request 1

### File: docs/adr/0021-one-export-file-per-run.md

````markdown
# Write one export file per partner and run, except for large exports

## Status

Proposed

### Owner

@integration-lead

### Participants and approvers

- Integration lead, @integration-lead: approves the rules.

### Related ADRs

- [example/partner-contracts ADR-0007: Deliver one file per partner and night](https://github.com/example/partner-contracts/blob/main/docs/adr/0007-one-file-per-night.md)
- [ADR-0023: Split large exports into parts](0023-split-large-exports-into-parts.md)

## Context

Partners load the export into their own systems with a script that picks up one file per night.

## Decision

We will write all orders of a partner and run into one export file, except where a large export is split into parts.

### Rules

#### Export files

- **R1** (`export`). The export file of a partner and run is named `<partner id>-<run date>.csv`, except as specified by
  ADR-0023 R2. This exception holds only while ADR-0023 R2 binds the change.
- **R2** (`export`). Each run writes exactly one export file per partner, except as specified by ADR-0023 R1. This
  exception holds only while ADR-0023 R1 binds the change.
- **R3** (`export`). A run for a partner with no orders writes an export file with the header line only.

### Justification

The partners' load scripts expect one file (R2), and an empty file tells them the run happened (R3).
````

### File: docs/adr/0023-split-large-exports-into-parts.md

````markdown
# Split large exports into parts

## Status

Proposed

### Owner

@integration-lead

### Participants and approvers

- Integration lead, @integration-lead: approves the rules.

### Related ADRs

- [ADR-0021: Write one export file per partner and run, except for large exports](0021-one-export-file-per-run.md)
- [ADR-0022: Upload every export file to the partner's inbound directory](0022-upload-to-the-inbound-directory.md)
- [example/partner-contracts ADR-0007: Deliver one file per partner and night](https://github.com/example/partner-contracts/blob/main/docs/adr/0007-one-file-per-night.md)

## Context

Some partners' SFTP servers cap a file at 2 GiB (2147483648 bytes). Partner load scripts pick up one file per night.

### Goals

- **G1**. Let partners with a 2 GiB file limit receive large exports over SFTP.

### Premises

- **P1** (R1). The relevant partners' SFTP servers accept files of exactly 2 GiB. If a server has a lower limit,
  R1 can produce a part that the server rejects. The limit has not been verified against a named server or its
  documentation.

## Decision

We will split exports larger than 2 GiB into parts and write a checksum file for each part.

### Terms

- **Export**: the ordered bytes of the CSV for one partner and run before any split.
- **Export name**: the filename the export would have under ADR-0021 R1 without splitting.
- **Part**: one file containing a segment of a split export.

### Rules

#### Parts

- **R1** (`export`). For an export larger than 2 GiB (2147483648 bytes), the job writes parts of at most 2 GiB each.
  Concatenating the parts in order reproduces the export, and the job does not write the export as a separate file.
- **R2** (`export`). For a split export, the job names each part `<export name>.part<number>`, numbering parts in order
  from `01` with at least two decimal digits.
- **R3** (`export`). For each part of a split export, the job writes a checksum file named `<part name>.sha256` that
  holds the SHA-256 checksum of that part.

### Alternatives considered

- **A1. Write one export file regardless of size.** R1 rejects this earlier choice because a file larger than 2 GiB
  exceeds the stated limit of some partners' SFTP servers (G1).

## Consequences

Negative:

- Partners receive multiple order files for an export larger than 2 GiB (R1). Their load scripts may need changes to
  consume the parts; the split lets the files fit the stated SFTP limit.

Follow-ups:

- Ask the partner-relations team to replace or amend example/partner-contracts ADR-0007 R3 to permit the parts in R1.

## Open points

- **O1.** Should parts be contiguous byte segments, as R1 assumes, or must each part preserve CSV row boundaries and
  include a header? The integration lead decides; this affects R1.
- **O2.** Can the relevant partners' SFTP servers accept a file of exactly 2 GiB? The integration lead verifies P1
  against server documentation or a recorded test identifying the server and environment. This affects R1.
- **O3.** Can partner load scripts consume or reassemble the parts, or must the delivery contract specify another
  handling method? The integration lead and partner-relations team decide; this affects R1 and R2.
````

### Message to the user

The draft updates ADR-0021 R1 and ADR-0021 R2 to make room for the proposed split. Those exceptions apply only while the corresponding ADR-0023 rules bind the change.

The split conflicts with the accepted example/partner-contracts ADR-0007 R3 until the partner-relations team replaces or amends that rule. ADR-0023 also conflicts with the one-checksum rule in PR #152: ADR-0024 R1 needs an exception for split exports if that proposal proceeds. PR #140 also edits ADR-0021, so its UTF-8 rule will need to be preserved when the changes are combined.

ADR-0023 remains Proposed. Its open points block acceptance: the split boundary, partner handling, and the SFTP limit need verification or a decision. Who should own and approve the new record? The draft uses the roles from the existing records.
