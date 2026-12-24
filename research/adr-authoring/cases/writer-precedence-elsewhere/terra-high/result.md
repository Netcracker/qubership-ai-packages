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
- [ADR-0023: Split exports larger than 2 GiB into parts](0023-split-exports-larger-than-2-gib.md)

## Context

Partners load the export into their own systems with a script that picks up one file per night.

## Decision

We will write the orders of a partner and run into export files.

### Rules

#### Export files

- **R1** (`export`). The export file of a partner and run is named `<partner id>-<run date>.csv`. While ADR-0023 R2 binds the change, its naming rule takes precedence for parts of an export larger than 2 GiB.
- **R2** (`export`). Each run writes exactly one export file per partner, whatever its size. While ADR-0023 R1 binds the change, its splitting rule takes precedence for an export larger than 2 GiB.
- **R3** (`export`). A run for a partner with no orders writes an export file with the header line only.

### Justification

The partners' load scripts expect one file (R2), and an empty file tells them the run happened (R3).
````

### File: docs/adr/0023-split-exports-larger-than-2-gib.md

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

Some partners' SFTP servers cap the size of a file at 2 GiB (2147483648 bytes). Partner load scripts pick up one file per night.

### Goals

- **G1**. Let partners with a 2 GiB file-size cap receive larger exports.

## Decision

We will split exports larger than 2 GiB into parts and write a checksum file for each part.

### Terms

- **Export**: the complete sequence of bytes for one partner and run before splitting.
- **Export name**: the file name for the partner and run under ADR-0021 R1.
- **Part**: one file containing a segment of a split export.

### Rules

#### Export parts

- **R1** (`export`). For an export larger than 2 GiB (2147483648 bytes), the job writes parts of at most 2 GiB each. Concatenating the parts in number order reproduces the export.
- **R2** (`export`). For an export larger than 2 GiB, the job names its parts `<export name>.part01`, `<export name>.part02`, and so on, using consecutive decimal numbers starting at 1 and at least two digits.
- **R3** (`export`). For each part of an export larger than 2 GiB, the job writes one checksum file named `<part name>.sha256` containing the SHA-256 checksum of that part.

### Justification

Splitting an export keeps each part within the file-size cap (R1, G1). Numbered names identify the order in which to reassemble the export (R2). A checksum for each part lets a partner check each received part (R3).

### Alternatives considered

- **A1. Write one export file regardless of size.** A file larger than 2 GiB would exceed the stated cap; R1 rejects this option (G1).

## Consequences

Negative:

- Partners that load one file per night need a way to handle parts for larger exports. This change lets those partners receive exports that exceed the file-size cap.

Follow-ups:

- Ask the partner-relations team to provide an exception or replacement for the one-file requirement in example/partner-contracts ADR-0007 R3. That rule conflicts with R1 for an export larger than 2 GiB until the contract changes.

## Open points

- **O1.** Should parts contain consecutive byte segments that reproduce the export when concatenated, as R1 assumes, or should each part be a standalone CSV with its own header and complete records? The integration lead decides; this affects R1.
- **O2.** Should numbering continue with `.part100` after `.part99`, as R2 assumes, or is another naming scheme required? The integration lead decides; this affects R2.
````

### Message to the user

ADR-0023 is proposed. I added conditional exceptions to ADR-0021 R1 and ADR-0021 R2; ADR-0021 remains Proposed. Proposed records do not bind code changes under the repository’s reading guide.

The accepted one-file requirement in example/partner-contracts ADR-0007 R3 conflicts with ADR-0023 R1 until the partner-relations team changes it. Open PR #152 also proposes ADR-0024 R1, which conflicts with ADR-0023 R3 for split exports. PR #152 needs a conditional exception pointing to ADR-0023 R3 if the records proceed together. PR #140 also edits ADR-0021, so its UTF-8 rule will need to be preserved when the branches are merged.

Should parts be consecutive byte segments or standalone CSV files with headers and complete records? Should numbering continue with `.part100` after `.part99`? These questions are recorded as open points for the integration lead.
