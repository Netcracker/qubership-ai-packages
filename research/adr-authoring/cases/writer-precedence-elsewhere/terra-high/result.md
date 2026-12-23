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

We will write the orders of a partner and run into export files.

### Rules

#### Export files

- **R1** (`export`). The export file of a partner and run is named `<partner id>-<run date>.csv`. While ADR-0023 R2 binds the change, ADR-0023 R2 takes precedence for the parts it names.
- **R2** (`export`). Each run writes exactly one export file per partner, whatever its size. While ADR-0023 R1 binds the change, ADR-0023 R1 takes precedence for exports larger than 2 GiB.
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

Some partners' SFTP servers cap a file at 2 GiB (2147483648 bytes). Partner load scripts pick up one file per night.

### Goals

- **G1**. Let partners with a 2 GiB file cap receive large exports.

## Decision

We will split exports larger than 2 GiB into parts and write a checksum file for each part.

### Terms

- **export**: the complete sequence of bytes for one partner and run before splitting.
- **export name**: the name the export would have as a single file.
- **part**: a file containing a segment of a split export.

### Rules

#### Export parts

- **R1** (`export`). When an export is larger than 2 GiB (2147483648 bytes), the export job writes it as multiple parts, each at most 2 GiB. Concatenating the parts in their numbered order reproduces the export.
- **R2** (`export`). For an export larger than 2 GiB, the export job names its parts `<export name>.part01`, `<export name>.part02`, and so on, using consecutive decimal numbers starting at 1 and at least two digits per number.

#### Checksums

- **R3** (`export`). For each part of an export larger than 2 GiB, the export job writes a checksum file named `<part name>.sha256` containing the SHA-256 checksum of that part.

### Justification

Splitting large exports lets partners with a file cap receive them (R1, G1). Numbered names identify the order of the parts (R2). A checksum for each part lets a partner verify each file separately (R3).

### Alternatives considered

- **A1. Write one export file regardless of size.** A file larger than the server's cap cannot be received by a partner with that cap (R1, G1).

## Consequences

Negative:

- Partner load scripts that expect one file per night need a way to handle parts. The size limit makes delivery possible to servers with the cap (R1, G1).

Follow-ups:

- Coordinate with the partner-relations team on a replacement for example/partner-contracts ADR-0007 R3 that permits the parts in R1 and preserves the intended rule for other exports. The replacement and this record need to be accepted together.

## Open points

- **O1.** Should parts be contiguous byte segments that can split a CSV row, as R1 permits, or must each part contain complete rows and its own header? The integration lead decides; this affects R1.
- **O2.** Should numbering continue with `.part100` after `.part99`, as R2 specifies, or should the export have a maximum number of parts? The integration lead decides; this affects R2.
````

### Message to the user

ADR-0023 is proposed. I added exceptions to ADR-0021 R1 and ADR-0021 R2, and adjusted its title and decision to accommodate them. PR #140 also edits ADR-0021; preserve its UTF-8 rule when resolving the overlap.

The proposed split conflicts with the accepted example/partner-contracts ADR-0007 R3. Partner relations needs to replace that rule before the split can bind, with both records accepted together.

PR #152 proposes ADR-0024 R1, which also conflicts with ADR-0023 R3. If PR #152 proceeds, ADR-0024 R1 needs a conditional exception pointing to ADR-0023 R3; until then, the two rules contradict each other for split exports.

Should parts be byte segments that may split CSV rows, or should each part contain complete rows and its own header? Should numbering continue with `.part100` after `.part99`, or should there be a maximum number of parts? These open points block acceptance of ADR-0023.
