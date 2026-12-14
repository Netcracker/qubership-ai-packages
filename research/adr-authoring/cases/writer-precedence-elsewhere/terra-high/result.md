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

- **R1** (`export`). The export file of a partner and run is named `<partner id>-<run date>.csv`. While ADR-0023 R2 binds the change, the part names it specifies take precedence for an export larger than 2 GiB.
- **R2** (`export`). Each run writes exactly one export file per partner, whatever its size. While ADR-0023 R1 binds the change, it takes precedence for an export larger than 2 GiB.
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

Some partners' SFTP servers cap a file at 2 GiB (2147483648 bytes). Partners load exports with scripts that pick up files each night.

## Decision

We will split exports larger than 2 GiB into parts and write a checksum file for each part.

### Terms

- **export**: the complete sequence of bytes for one partner and run before splitting.
- **export name**: the name the export would have under ADR-0021 R1.
- **part**: one file containing a segment of a split export.

### Rules

#### Export parts

- **R1** (`export`). For an export larger than 2 GiB (2147483648 bytes), the job writes the export as multiple parts, each no larger than 2 GiB. Concatenating the parts in part-number order reproduces the export.
- **R2** (`export`). For an export larger than 2 GiB, the job names its parts `<export name>.part01`, `<export name>.part02`, and so on, using consecutive decimal numbers starting at 1 and at least two digits per number.

#### Checksums

- **R3** (`export`). For each part of an export larger than 2 GiB, the job writes a checksum file named `<part name>.sha256` containing the SHA-256 checksum of that part.

### Justification

The part size limit lets partners with a 2 GiB SFTP file cap receive large exports (R1). Numbered part names identify their order (R2). A checksum for each part lets a partner check each received part (R3).

### Alternatives considered

- **A1. Deliver a large export as one file.** Rejected by R1: a server with a 2 GiB file cap cannot receive it.

## Consequences

Negative:

- Partners that expect one file per night need to handle multiple parts for large exports (R1).
- A split can fall inside a CSV record or an encoded character (R1).

Follow-ups:

- Ask the partner-relations team to replace example/partner-contracts ADR-0007 R3 with rules that permit the parts in R1 and cover the remaining delivery cases.

## Open points

- **O1.** For R1, should parts be arbitrary byte segments, as assumed, or must each part preserve CSV record and character boundaries? The integration lead decides.
- **O2.** For R2, should numbering continue with `.part100` after `.part99`, as assumed, or is there a maximum number of parts? The integration lead decides.
- **O3.** For R3, what format should the checksum file use, and should checksum files also be uploaded to the partner? The integration lead decides.
````

### Message to the user

ADR-0023 records the split and per-part checksums. ADR-0021 R1 and R2 now give way to the new part rules while those rules bind. Both records remain Proposed, so they do not bind changes under the reading guide’s default statuses.

The split conflicts with accepted example/partner-contracts ADR-0007 R3. The partner-relations team needs to replace that rule with coverage for split exports and the remaining delivery cases; the rules contradict each other until the replacement takes effect. PR #152’s proposed ADR-0024 R1 also conflicts with the per-part checksum rule and needs an exception for split exports while ADR-0023 R3 binds. The two rules contradict each other until that exception is added. PR #140 also edits ADR-0021, so its UTF-8 rule needs to be preserved when the changes are combined.

The record assumes byte-wise splitting and numbering beyond `.part99`. Should parts instead preserve CSV record and character boundaries, and should there be a maximum part count? What checksum-file format should the job use, and should it upload the checksum files to the partner?
