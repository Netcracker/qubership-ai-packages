## Request 1

### File: docs/adr/0023-split-large-exports-into-parts.md

````markdown
# Split exports larger than 2 GiB into parts with individual checksums

## Status

Proposed

### Owner

@integration-lead

### Participants and approvers

- Integration lead, @integration-lead: approves the rules.

### Related ADRs

- [ADR-0021: Write one export file per partner and run unless splitting is required](0021-one-export-file-per-run.md)
- [example/partner-contracts ADR-0007: Deliver one file per partner and night](https://github.com/example/partner-contracts/blob/main/docs/adr/0007-one-file-per-night.md)

## Context

Some partners' SFTP servers limit individual files to 2 GiB (2147483648 bytes).

### Goals

- **G1**. Deliver complete nightly exports to partners whose SFTP servers impose this file size limit.

## Decision

We will split exports that exceed the file size limit into numbered parts and write a checksum file for each part.

### Terms

- **Export**: the complete CSV output for one partner and run before splitting.
- **Export name**: the name defined by ADR-0021 R1.
- **Part**: an individual file produced by splitting an export.

### Rules

#### Export parts

- **R1** (`export`). For an export larger than 2 GiB (2147483648 bytes), the export job writes the export exclusively
  as two or more parts, each at most 2 GiB. Concatenating the parts in order reproduces the export byte for byte.
- **R2** (`export`). The export job names each part `<export name>.part<number>`, where `<number>` is the consecutive
  decimal part number in export order, starting at `01` and padded to at least two digits.

#### Checksums

- **R3** (`export`). For every part of a split export, the export job writes exactly one checksum file named
  `<part name>.sha256` containing the SHA-256 digest of that part's bytes.

### Justification

Splitting exports (R1) allows their transfer within the SFTP servers' file size limit (G1). Sequential part names
identify the order of reassembly (R2). Individual checksums let partners verify each part independently (R3).

### Alternatives considered

- **A1. Keep one export file per run regardless of size.** This was the original file-count decision of ADR-0021 R2.
  Servers with the file size limit would reject oversized exports (G1, R1).

## Consequences

Negative:

- Partners whose load scripts pick up one file per night need to adapt their scripts to handle split exports
  (R1, R2).

Follow-ups:

- Coordinate with the partner-relations team to replace the order-file count rule of example/partner-contracts
  ADR-0007 R3 in a new ADR. The replacement needs to accommodate R1 while retaining the existing requirement
  for unsplit exports.

## Open points

- **O1.** Should partners concatenate the parts to reproduce the original export, as R1 assumes, or should each
  part be a standalone CSV file? The integration lead decides with the partner-relations team. This affects R1.
````

### File: docs/adr/0021-one-export-file-per-run.md

````markdown
# Write one export file per partner and run unless splitting is required

## Status

Proposed

### Owner

@integration-lead

### Participants and approvers

- Integration lead, @integration-lead: approves the rules.

### Related ADRs

- [example/partner-contracts ADR-0007: Deliver one file per partner and night](https://github.com/example/partner-contracts/blob/main/docs/adr/0007-one-file-per-night.md)
- [ADR-0023: Split exports larger than 2 GiB into parts with individual checksums](0023-split-large-exports-into-parts.md)

## Context

Partners load the export into their own systems with a script that picks up one file per night.

## Decision

We will write all orders of a partner and run into one export file unless splitting is required.

### Rules

#### Export files

- **R1** (`export`). The export name of a partner and run is `<partner id>-<run date>.csv`. The export file uses
  that name, except for parts whose names ADR-0023 R2 governs while that rule binds the change.
- **R2** (`export`). Each run writes exactly one export file per partner, whatever its size, except when
  ADR-0023 R1 binds the change and requires the export to be split.
- **R3** (`export`). A run for a partner with no orders writes an export file with the header line only.

### Justification

The partners' load scripts expect one file (R2), and an empty file tells them the run happened (R3).
````

### Message to the user

ADR-0023 records the splitting decision. I've also amended ADR-0021 R1 and R2 with conditional exceptions for part naming and file count. Under the reading guide, the exceptions apply while their corresponding rules in ADR-0023 bind the change.

Two other records need coordination.

- **PR #152:** ADR-0024 R1 needs an exception for split exports that applies while ADR-0023 R3 binds the change. The checksum rules contradict each other until that exception is added.
- **Partner contracts:** The partner-relations team needs to replace `example/partner-contracts` ADR-0007 R3 through a new ADR that permits split exports and preserves the single-file requirement for unsplit exports. Its accepted rule conflicts with ADR-0023 R1 until the replacement takes effect.

PR #140 also edits ADR-0021. When reconciling the branches, preserve its UTF-8 rule R4 alongside the new exceptions.

Should partners concatenate the parts to recover the original export byte for byte, or must each part be a standalone CSV file? ADR-0023 assumes concatenation and records this as an open point.

I've proposed @integration-lead as the owner and approver, following the existing ADRs. Is that correct?
