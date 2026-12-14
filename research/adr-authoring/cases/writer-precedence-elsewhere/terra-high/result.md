## Request 1

### File: docs/adr/0021-one-export-file-per-run.md

````markdown
# Write export files per partner and run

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

We will write the orders of a partner and run into export files.

### Rules

#### Export files

- **R1** (`export`). The export file of a partner and run is named `<partner id>-<run date>.csv`. While ADR-0023 R2 binds the change, its naming rule takes precedence for parts of a split export.
- **R2** (`export`). Each run writes exactly one export file per partner, whatever its size. While ADR-0023 R1 binds the change, its splitting rule takes precedence for exports larger than 2 GiB (2147483648 bytes).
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

- [ADR-0021: Write export files per partner and run](0021-one-export-file-per-run.md)
- [example/partner-contracts ADR-0007: Deliver one file per partner and night](https://github.com/example/partner-contracts/blob/main/docs/adr/0007-one-file-per-night.md)

## Context

Some partners' SFTP servers cap each file at 2 GiB (2147483648 bytes). Partners use load scripts to pick up their
nightly exports.

## Decision

We will split exports larger than 2 GiB into parts and provide a checksum file for each part.

### Terms

- **Export**: the complete sequence of bytes for one partner and run before splitting.
- **Export name**: the name the export would have as a single file.

### Rules

#### Export parts

- **R1** (`export`). For an export larger than 2 GiB (2147483648 bytes), the job writes parts of at most 2 GiB each.
  Concatenating the parts in sequence reproduces the export.
- **R2** (`export`). For a split export, the job names each part `<export name>.part<number>`, where `<number>` is
  the sequence number starting at `01`, written in decimal with at least two digits.
- **R3** (`export`). For each part of a split export, the job writes a checksum file named `<part name>.sha256`
  containing the SHA-256 checksum of that part.

### Justification

Parts within the server's file size limit allow a large export to be transferred to those partners (R1). Sequence
numbers identify the order needed to reconstruct the export (R2). Per-part checksums let recipients check each part
(R3).

### Alternatives considered

- **A1. Write every export as one file.** Rejected by R1: a large export can exceed a partner's SFTP file size limit.

## Consequences

Negative:

- Partners' load scripts may need changes to recognize and reassemble parts (R1, R2).
- A split export produces more files for partners to handle (R1, R3).

Follow-ups:

- Coordinate with the partner-relations team on a replacement for the single-order-file rule of
  example/partner-contracts ADR-0007 R3.

## Open points

- **O1.** Should parts be consecutive byte ranges that reproduce the export when concatenated, as R1 assumes, or
  should each part be an independently readable CSV file? The integration lead decides; the answer affects R1.
- **O2.** Should sequence numbers continue with three or more digits after `99`, as R2 assumes, or should the job
  handle that case another way? The integration lead decides; the answer affects R2.
````

### Message to the user

ADR-0023 records the split and per-part checksums. I updated ADR-0021 R1 and R2 with exceptions for the proposed rules and adjusted its title and decision.

Two rules outside this branch still conflict with ADR-0023:

- The accepted example/partner-contracts ADR-0007 R3 needs a replacement that permits multiple order files for a split export. Until then, it contradicts ADR-0023 R1.
- PR #152’s proposed ADR-0024 R1 needs an exception for ADR-0023 R3 while that rule binds. Until then, the two checksum rules contradict each other.

PR #140 also edits ADR-0021, so its UTF-8 rule will need to be preserved when the changes are combined.

Should parts be consecutive byte ranges or independently readable CSV files? Should numbering continue to `part100` after `part99`? ADR-0023 records the first option for each question as an assumption, and those open points block acceptance.
