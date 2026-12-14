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

- **R1** (`export`). The export file of a partner and run is named `<partner id>-<run date>.csv`. While ADR-0023 R2 binds the change, ADR-0023 R2 governs the names of parts of a split export.
- **R2** (`export`). Each run writes exactly one export file per partner, whatever its size. While ADR-0023 R1 binds the change, ADR-0023 R1 governs exports larger than 2 GiB.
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
- [example/partner-contracts ADR-0007: Deliver one file per partner and night](https://github.com/example/partner-contracts/blob/main/docs/adr/0007-one-file-per-night.md)

## Context

Some partners' SFTP servers cap the size of a file at 2 GiB (2147483648 bytes). Partners' load scripts pick up one file per night.

## Decision

We will split exports larger than 2 GiB into parts and write a checksum file for each part.

### Terms

- **Export**: the complete sequence of bytes for one partner and run before splitting.
- **Export name**: the name the export would have as one file.

### Rules

#### Export parts

- **R1** (`export`). When an export is larger than 2 GiB (2147483648 bytes), the job writes it as multiple parts, each at most 2 GiB. Concatenating the parts in sequence yields the complete export.
- **R2** (`export`). For an export larger than 2 GiB, the job names each part `<export name>.part<number>`, with consecutive decimal numbers starting at `01` and padded to at least two digits.

#### Checksums

- **R3** (`export`). For each part of an export larger than 2 GiB, the job writes a checksum file named `<part name>.sha256` containing the SHA-256 checksum of that part.

### Justification

Splitting an export lets partners with a 2 GiB file limit receive it (R1). Sequential names identify the order of the parts (R2), and a checksum for each part lets a recipient check each file (R3).

### Alternatives considered

- **A1. Write a large export as one file.** Rejected by R1: a partner with a 2 GiB file limit cannot receive it.

## Consequences

Negative:

- Partners' load scripts must handle multiple files for a large export, and may need to reconstruct the export before loading it (R1).

Follow-ups:

- Coordinate with the partner-relations team on a replacement for example/partner-contracts ADR-0007 R3 that permits the delivery of parts for a large export and preserves the intended rule for other exports.

## Open points

- **O1.** Should part numbers continue with `100` after `99`, as R2 assumes, or should another naming scheme apply? The integration lead decides; this affects R2.
- **O2.** Should parts be arbitrary consecutive byte ranges, as R1 permits, or must boundaries preserve complete CSV records or UTF-8 characters? The integration lead decides; this affects R1.
````

### Message to the user

ADR-0023 is proposed. I updated ADR-0021 R1 and R2 with exceptions that apply while the corresponding ADR-0023 rules bind a change. PR #140 also edits ADR-0021, so its UTF-8 rule needs to be preserved when the changes are combined.

The proposed split conflicts with the accepted example/partner-contracts ADR-0007 R3. The partner-relations team needs to replace that rule with one that permits parts for large exports and retains the intended behavior for other exports. The rules contradict each other until that replacement is accepted.

PR #152’s proposed ADR-0024 R1 also conflicts with ADR-0023 R3. ADR-0024 R1 needs an exception for ADR-0023 R3 while that rule binds; the two rules contradict each other for split exports until it has one.

Should numbering continue with `.part100` after `.part99`? Must part boundaries preserve complete CSV records or UTF-8 characters, or may they split at any byte? These questions remain open in ADR-0023.
