## Request 1

### File: docs/adr/0023-split-large-exports.md

````markdown
# Split exports larger than 2 GiB and write a checksum for each part

## Status

Proposed

### Owner

@integration-lead

### Participants and approvers

- Integration lead, @integration-lead: approves the rules.

### Related ADRs

- [ADR-0021: Write one export file per partner and run unless splitting applies](0021-one-export-file-per-run.md)
- [example/partner-contracts ADR-0007: Deliver one file per partner and night](https://github.com/example/partner-contracts/blob/main/docs/adr/0007-one-file-per-night.md)

## Context

Some partners' SFTP servers accept files of at most 2 GiB (2147483648 bytes). A partner's nightly export can exceed this limit.

### Goals

- **G1**. Deliver all orders to partners whose SFTP servers limit the size of individual files.

## Decision

We will split oversized exports into numbered parts and write a checksum file for each part.

### Terms

- **Export name**: the filename that ADR-0021 R1 assigns to the export if written as a single file.
- **Part**: an export file produced by splitting the export for one partner and run.

### Rules

#### Export files

- **R1** (`export`). If an export would exceed 2 GiB (2147483648 bytes) as a single file, the export job writes the complete export as multiple parts of at most 2 GiB each.
- **R2** (`export`). The export job names each part `<export name>.part<NN>`, where `<NN>` is a consecutive decimal number in export order, starting at `01` and padded to at least two digits.

#### Checksums

- **R3** (`export`). For each part, the export job writes exactly one checksum file named `<part name>.sha256` containing the SHA-256 checksum of that part's bytes.

### Justification

Splitting oversized exports keeps each part within the partner's SFTP file size limit (R1, G1).
Sequential filenames identify the export and the order of its parts (R2).
Partners can verify the integrity of each part independently (R3).

### Alternatives considered

- **A1. Write a single export file regardless of its size.** Rejected by R1 because an oversized file exceeds the SFTP server's limit (G1).

## Consequences

Negative:

- Partners whose load scripts expect one export file need to adapt those scripts to process split exports (R1, R2).

Follow-ups:

- Coordinate with the partner-relations team to replace the file-count rule of example/partner-contracts ADR-0007 R3 with a rule that accommodates exports split under R1.
````

### File: docs/adr/0021-one-export-file-per-run.md

````markdown
# Write one export file per partner and run unless splitting applies

## Status

Proposed

### Owner

@integration-lead

### Participants and approvers

- Integration lead, @integration-lead: approves the rules.

### Related ADRs

- [example/partner-contracts ADR-0007: Deliver one file per partner and night](https://github.com/example/partner-contracts/blob/main/docs/adr/0007-one-file-per-night.md)
- [ADR-0023: Split exports larger than 2 GiB and write a checksum for each part](0023-split-large-exports.md)

## Context

Partners load the export into their own systems with a script that picks up one file per night.

## Decision

We will write all orders of a partner and run into one export file unless the export must be split.

### Rules

#### Export files

- **R1** (`export`). The export file of a partner and run is named `<partner id>-<run date>.csv`. For parts, the naming rule of ADR-0023 R2 takes precedence while that rule binds the change.
- **R2** (`export`). Each run writes exactly one export file per partner, whatever its size. For exports subject to the splitting rule of ADR-0023 R1, that rule takes precedence while it binds the change.
- **R3** (`export`). A run for a partner with no orders writes an export file with the header line only.

### Justification

The partners' load scripts expect one file (R2), and an empty file tells them the run happened (R3).
````

### Message to the user

Added ADR-0023 as `Proposed`, with @integration-lead as the owner and approver. Updated the title, Decision, and rules R1 and R2 of ADR-0021 to accommodate split exports whenever the corresponding ADR-0023 rules bind a change.

Three dependencies need coordination.

- **PR #140** also edits ADR-0021. Coordinate the merge to preserve its UTF-8 rule and both new exceptions.
- **PR #152** introduces ADR-0024 R1, which contradicts ADR-0023 R3 for split exports. Its rule needs an exception giving precedence to ADR-0023 R3 for split exports while that rule binds the change.
- **example/partner-contracts ADR-0007 R3** is Accepted and contradicts ADR-0023 R1. The partner-relations team needs to replace that rule through a new ADR that permits multiple order files for split exports and requires one order file otherwise.
