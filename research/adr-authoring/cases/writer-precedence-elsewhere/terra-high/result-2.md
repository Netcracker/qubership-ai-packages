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
- [ADR-0023: Split exports larger than 2 GiB into parts](0023-split-large-exports-into-parts.md)

## Context

Partners load the export into their own systems with a script that picks up one file per night.

## Decision

We will write a partner's orders for a run into export files, subject to the exceptions in ADR-0023.

### Rules

#### Export files

- **R1** (`export`). The export file of a partner and run is named `<partner id>-<run date>.csv`.
  When ADR-0023 R2 binds the change, it takes precedence for parts of an export.
- **R2** (`export`). Each run writes exactly one export file per partner, whatever its size.
  When ADR-0023 R1 binds the change, it takes precedence for exports larger than 2 GiB.
- **R3** (`export`). A run for a partner with no orders writes an export file with the header line only.

### Justification

The partners' load scripts expect one file (R2), and an empty file tells them the run happened (R3).
````

### File: docs/adr/0023-split-large-exports-into-parts.md

````markdown
# Split exports larger than 2 GiB into parts

## Status

Proposed

### Owner

<owner>

### Participants and approvers

- <role>, <account>: approves the rules.

### Related ADRs

- [ADR-0021: Write export files per partner and run](0021-one-export-file-per-run.md)
- [example/partner-contracts ADR-0007: Deliver one file per partner and night](https://github.com/example/partner-contracts/blob/main/docs/adr/0007-one-file-per-night.md)

## Context

Some partners' SFTP servers cap a file at 2 GiB (2147483648 bytes). Partners load exports with scripts that pick up
one file per night. The partner contract also has a rule about the number of order files delivered each night
(example/partner-contracts ADR-0007 R3).

### Goals

- **G1**. Let partners with a 2 GiB file limit receive a large export.

## Decision

We will split an export larger than 2 GiB into parts and write a checksum file for each part.

### Terms

- **export**: the complete sequence of bytes for one partner's orders in one run, before splitting.
- **export name**: the name the export would have as a single file.

### Rules

#### Export parts

- **R1** (`export`). When an export is larger than 2 GiB (2147483648 bytes), the job writes it as multiple parts,
  each at most 2 GiB (2147483648 bytes). Concatenating the parts in sequence produces the export.
- **R2** (`export`). For an export larger than 2 GiB, the job names its parts `<export name>.part01`,
  `<export name>.part02`, and so on. The sequence starts at 1 and uses decimal numbers padded to at least two digits.

#### Checksums

- **R3** (`export`). For each part of an export larger than 2 GiB, the job writes a file named
  `<part name>.sha256` containing the SHA-256 checksum of that part.

### Justification

Splitting a large export into capped parts lets a server with the stated file limit receive each part (R1, G1).
Sequential names distinguish the parts, and a checksum for each part lets a partner check it separately (R2, R3).

### Alternatives considered

- **A1. Write a large export as one file.** A server with a 2 GiB file limit cannot receive that export (R1, G1).

## Consequences

Negative:

- Partners whose load scripts pick up one file per night need a way to process the parts of a large export. This cost
  permits delivery to servers with a 2 GiB file limit (R1, G1).

Follow-ups:

- Have the partner-relations team replace example/partner-contracts ADR-0007 R3 with a rule that permits the parts
  governed by R1. Until then, the two rules conflict for a split export.

## Open points

- **O1.** Should parts be byte slices that reconstruct the export by concatenation, as R1 assumes, or should each part
  be a standalone CSV with its own header and complete rows? The integration lead decides; this affects R1.
- **O2.** Should part numbers continue with `part100` after `part99`, as R2 assumes, or should another naming scheme
  apply? The integration lead decides; this affects R2.
- **O3.** What representation should a checksum file use, such as a hexadecimal digest alone or a digest with the
  part name? The integration lead decides; this affects R3.
````

### Message to the user

I drafted ADR-0023 and added conditional exceptions to ADR-0021 R1 and R2. ADR-0021’s title and decision now account for those exceptions. The proposed records do not bind changes under the reading guide’s default status rules.

The split conflicts with the accepted rule in [example/partner-contracts ADR-0007](https://github.com/example/partner-contracts/blob/main/docs/adr/0007-one-file-per-night.md) R3 until the partner-relations team replaces that rule to permit parts. PR #152’s proposed ADR-0024 R1 also conflicts with ADR-0023 R3 for split exports; it needs a conditional exception for ADR-0023 R3 if PR #152 proceeds. PR #140 also edits ADR-0021, so its UTF-8 rule needs to be preserved when the changes are reconciled.

Who owns ADR-0023, and who approves its rules? Should parts be byte slices or standalone CSV files? Should numbering continue with `part100` after `part99`? What format should each checksum file contain? These open points keep ADR-0023 proposed.
