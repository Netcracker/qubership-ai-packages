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
- [ADR-0023: Split exports larger than 2 GiB into parts](0023-split-exports-larger-than-2-gib-into-parts.md)

## Context

Partners load the export into their own systems with a script that picks up one file per night.

## Decision

We will write the orders of a partner and run into export files.

### Rules

#### Export files

- **R1** (`export`). The export file of a partner and run is named `<partner id>-<run date>.csv`. While ADR-0023 R2 binds the change, ADR-0023 R2 takes precedence for parts of an export larger than 2 GiB.
- **R2** (`export`). Each run writes exactly one export file per partner, whatever its size. While ADR-0023 R1 binds the change, ADR-0023 R1 takes precedence for an export larger than 2 GiB.
- **R3** (`export`). A run for a partner with no orders writes an export file with the header line only.

### Justification

The partners' load scripts expect one file (R2), and an empty file tells them the run happened (R3).
````

### File: docs/adr/0023-split-exports-larger-than-2-gib-into-parts.md

````markdown
# Split exports larger than 2 GiB into parts

## Status

Proposed

### Owner

<owner>

### Participants and approvers

- Integration lead, @integration-lead: approves the rules.

### Related ADRs

- [ADR-0021: Write export files per partner and run](0021-one-export-file-per-run.md)
- [example/partner-contracts ADR-0007: Deliver one file per partner and night](https://github.com/example/partner-contracts/blob/main/docs/adr/0007-one-file-per-night.md)

## Context

Some partners' SFTP servers cap a file at 2 GiB (2147483648 bytes).

### Goals

- **G1**. Let partners with a 2 GiB file limit receive large exports.

### Premises

- **P1** (R1, R2, R3). Partners can load an export delivered as parts with separate checksum files. The available
  information does not establish this for any partner. If a partner cannot load them, the delivery does not meet G1.

## Decision

We will split exports larger than 2 GiB into parts and write a checksum file for each part.

### Terms

- **Export**: the complete order data for one partner and run, before splitting.
- **Export name**: the name the export would have as a single file.
- **Part**: one of the files containing the data of a split export.

### Rules

#### Export parts

- **R1** (`export`). For an export larger than 2 GiB (2147483648 bytes), the export job writes two or more parts,
  each at most 2 GiB (2147483648 bytes), and writes no unsplit export file. Concatenating the parts in part-number
  order reproduces the export byte for byte.
- **R2** (`export`). For an export larger than 2 GiB, the export job names its parts `<export name>.part01`,
  `<export name>.part02`, and so on. Part numbers start at 1, increase consecutively, and use at least two decimal
  digits, with leading zeros where needed.

#### Checksums

- **R3** (`export`). For each part of an export larger than 2 GiB, the export job writes a checksum file named
  `<part name>.sha256` containing the SHA-256 checksum of that part.

### Alternatives considered

- **A1. Write one export file regardless of size.** This reverses the earlier choice for large exports: a file larger
  than 2 GiB exceeds the stated server limit (R1, G1).

## Consequences

Negative:

- Partners that expect one file per night may need to change their load scripts to process parts (R1, R2, R3).

Follow-ups:

- Ask the partner-relations team to change example/partner-contracts ADR-0007 R3 so it permits the delivery required
  by R1 while R1 binds.

## Open points

- **O1.** Should parts be byte slices that concatenate into the original export, as R1 assumes, or independently
  readable CSV files with their own headers? The integration lead decides; this affects R1.
- **O2.** Should part numbers continue with `100`, as R2 assumes, or should the export have another naming scheme or
  limit when it needs more than 99 parts? The integration lead decides; this affects R2.
- **O3.** What representation should each checksum file use for the SHA-256 checksum? The integration lead decides;
  this affects R3.
- **O4.** Which partners can load parts and their checksum files? The integration lead verifies P1 with the partners
  and records evidence from their environments or contracts.
````

### Message to the user

ADR-0023 is proposed. I added exceptions to ADR-0021 R1 and ADR-0021 R2, and updated its title and decision to accommodate them. The reading guide’s default means proposed records do not bind code changes until accepted.

The new decision conflicts with **example/partner-contracts ADR-0007 R3** until the partner-relations team replaces that accepted rule or provides a replacement that permits the split delivery. It also conflicts with **ADR-0024 R1** in PR #152: that rule needs an exception for ADR-0023 R3 while ADR-0023 R3 binds. Coordinate the edits to ADR-0021 with PR #140, which also changes that file and adds the UTF-8 rule.

Who should own ADR-0023? Should parts concatenate byte for byte into the export, or should each part be an independently readable CSV with its own header? Should numbering continue at `.part100`, or should there be another scheme or a limit? What format should the checksum files use, and which partners can confirm they can load the parts and checksums?
