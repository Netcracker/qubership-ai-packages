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

We will write all orders of a partner and run into export files.

### Rules

#### Export files

- **R1** (`export`). The export file of a partner and run is named `<partner id>-<run date>.csv`. While ADR-0023 R2 binds the change, it determines the names of parts of an export larger than 2 GiB.
- **R2** (`export`). Each run writes exactly one export file per partner, whatever its size. While ADR-0023 R1 binds the change, it determines the files written for an export larger than 2 GiB.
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

@integration-lead

### Participants and approvers

- Integration lead, @integration-lead: approves the rules.

### Related ADRs

- [ADR-0021: Write export files per partner and run](0021-one-export-file-per-run.md)
- [example/partner-contracts ADR-0007: Deliver one file per partner and night](https://github.com/example/partner-contracts/blob/main/docs/adr/0007-one-file-per-night.md)

## Context

Some partners' SFTP servers cap a file at 2 GiB (2147483648 bytes). Partners load nightly exports with scripts that pick up a file for each night.

## Decision

We will split exports larger than 2 GiB into parts and write a checksum file for each part.

### Terms

- **Export**: the complete sequence of bytes containing one partner's orders for one run, including the header.
- **Export name**: the name specified for the partner and run by ADR-0021 R1.
- **Part**: one file containing a portion of a split export.

### Rules

#### Export parts

- **R1** (`export`). When an export is larger than 2 GiB (2147483648 bytes), the job writes it as parts, each at most 2 GiB. Concatenating the parts in numeric order reproduces the export byte for byte.
- **R2** (`export`). For an export larger than 2 GiB, the job names its parts `<export name>.part01`, `<export name>.part02`, and so on, using consecutive decimal numbers starting at 1 and at least two digits per number.

#### Checksums

- **R3** (`export`). For each part of an export larger than 2 GiB, the job writes a checksum file named `<part name>.sha256` containing the SHA-256 checksum of that part.

### Justification

Parts within the server's file limit let partners with that limit receive large exports (R1). Numbered names identify the order in which to reconstruct the export (R2). A checksum for each part lets a partner check that part independently (R3).

### Alternatives considered

- **A1. Write a single file regardless of export size.** Rejected by R1: a server with a 2 GiB file limit cannot receive a larger file.

## Consequences

Negative:

- Partners' load scripts need to recognize and process multiple parts for a large export. Byte boundaries can split a CSV record or an encoded character (R1).
- Partners need to handle a checksum file for each part (R3).

Follow-ups:

- Coordinate with the partner-relations team on an exception or replacement for the delivery rule in example/partner-contracts ADR-0007 R3.

## Open points

- **O1.** Should parts be contiguous byte ranges, including boundaries inside CSV records or encoded characters, or must boundaries preserve records? The integration lead decides; this affects R1.
- **O2.** Should part numbers use at least two digits, including `.part100` after `.part99`, or is there another convention for exports requiring more than 99 parts? The integration lead decides; this affects R2.
- **O3.** What format should each checksum file use, and should the job upload checksum files to the partner's SFTP server? The integration lead decides; this affects R3 and any upload rule.
````

### Message to the user

I drafted ADR-0023 and added exceptions to ADR-0021 R1 and R2, along with changes to its title and Decision. Both records remain Proposed, so neither binds changes under the reading guide’s default statuses.

The proposed split conflicts with accepted example/partner-contracts ADR-0007 R3 for large exports. The partner-relations team needs to replace that rule or provide an exception for ADR-0023 R1; the rules contradict each other until then.

PR #152’s proposed ADR-0024 R1 also conflicts with ADR-0023 R3 for large exports. If PR #152 proceeds, its rule needs an exception for ADR-0023 R3 while that rule binds. PR #140 also edits ADR-0021; its UTF-8 rule should be preserved when the changes are combined.

The draft assumes @integration-lead owns and approves the new record. Is that ownership correct? Please also resolve ADR-0023’s open points on part boundaries, numbering beyond 99, and checksum format and upload before acceptance.
