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

We will write all orders of a partner and run into one export file, except where ADR-0023 applies.

### Rules

#### Export files

- **R1** (`export`). The export file of a partner and run is named `<partner id>-<run date>.csv`. While ADR-0023 R2
  binds the change, ADR-0023 R2 takes precedence for the names of parts.
- **R2** (`export`). Each run writes exactly one export file per partner, whatever its size. While ADR-0023 R1 binds the
  change, ADR-0023 R1 takes precedence for exports larger than 2 GiB.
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

TBD

### Participants and approvers

- TBD: approves the rules.

### Related ADRs

- [ADR-0021: Write one export file per partner and run, except for large exports](0021-one-export-file-per-run.md)
- [example/partner-contracts ADR-0007: Deliver one file per partner and night](https://github.com/example/partner-contracts/blob/main/docs/adr/0007-one-file-per-night.md)

## Context

Some partners' SFTP servers cap a file at 2 GiB (2147483648 bytes). Partner load scripts pick up one file per night.
The partner contract addresses the number of order files in example/partner-contracts ADR-0007 R3.

### Goals

- **G1**. Let partners with a 2 GiB file limit receive large exports.

## Decision

We will split exports larger than 2 GiB into parts and write a checksum file for each part.

### Terms

- **Export**: the complete byte sequence of orders for one partner and run, including its header.
- **Export name**: the filename the export would have under ADR-0021 R1.
- **Part**: one of the files containing consecutive bytes of a split export.

### Rules

#### Export parts

- **R1** (`export`). For an export larger than 2 GiB (2147483648 bytes), the job writes the export as two or more
  parts, each at most 2 GiB. Concatenating the parts in part-number order reproduces the export.
- **R2** (`export`). For an export larger than 2 GiB, the job names its parts `<export name>.part01`,
  `<export name>.part02`, and so on. Part numbers start at 1, increase consecutively, and have at least two digits.
- **R3** (`export`). For each part of an export larger than 2 GiB, the job writes a checksum file named
  `<part name>.sha256` containing the SHA-256 checksum of that part.

### Justification

Parts bounded by the server's file limit let partners with that limit receive a large export (R1, G1). Numbered names
let a recipient determine the order in which to reconstruct the export (R2). A checksum for each part lets a recipient
check each part separately (R3).

### Alternatives considered

- **A1. Deliver every export as one file.** A file larger than the server's limit cannot be delivered to a partner
  whose server has that limit (G1).

## Consequences

Positive:

- Partners with a 2 GiB file limit can receive large exports as parts (R1, G1).

Negative:

- Partner load scripts that expect one file need changes to handle parts (R1, R2).

Follow-ups:

- Ask the partner-relations team to change example/partner-contracts ADR-0007 R3 to permit the parts in ADR-0023 R1.

## Open points

- **O1.** Should parts contain consecutive bytes that reconstruct the export, as R1 assumes, or must each part also be
  a complete CSV file with its own header and row boundaries? The integration lead and partner-relations team decide.
  This affects R1.
- **O2.** What checksum file format should recipients use for R3: a hexadecimal digest alone, or a format that also
  includes the part name? The integration lead and partner-relations team decide.
````

### Message to the user

I drafted ADR-0023 and added conditional exceptions to ADR-0021 R1 and ADR-0021 R2. ADR-0023 is Proposed, so it does not bind changes under the repository’s reading guide.

The proposed parts in ADR-0023 R1 conflict with the accepted example/partner-contracts ADR-0007 R3. The partner-relations team needs to replace that rule to allow the parts; the rules contradict each other until it does.

PR #152’s proposed ADR-0024 R1 also conflicts with ADR-0023 R3. If PR #152 proceeds, ADR-0024 R1 needs a conditional exception for ADR-0023 R3 while ADR-0023 R3 binds; the rules contradict each other until that exception is added. PR #140 also edits ADR-0021, so its UTF-8 rule needs to be preserved when the branches are combined.

Who should own and approve ADR-0023? Should parts be consecutive byte segments or independently readable CSV files with headers and complete rows? What checksum file format should partners receive?
