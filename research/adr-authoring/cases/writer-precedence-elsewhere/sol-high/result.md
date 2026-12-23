## Request 1

### File: docs/adr/0023-split-oversized-exports.md

````markdown
# Split oversized exports and write a checksum file for each part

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
Partners' load scripts expect one order file per night.

### Goals

- **G1**. Deliver exports of any size to partners whose SFTP servers impose this file size limit.

## Decision

We will split oversized exports into parts and write a checksum file for each part.

### Terms

- **Complete export**: the full sequence of export bytes for one partner and run before splitting.
- **Export name**: the name defined by ADR-0021 R1.
- **Part**: an export file produced by splitting a complete export under R1.

### Rules

#### Export parts

- **R1** (`export`). When a complete export exceeds 2 GiB (2147483648 bytes), the export job writes
  it as two or more parts, each of at most 2 GiB. Concatenating the parts in order reproduces the
  complete export byte for byte. The parts are the only export files produced for delivery
  to that partner for that run.
- **R2** (`export`). Each part is named `<export name>.part<number>`. Part numbers are consecutive
  decimal integers starting at 1, padded to at least two digits, in the order of the parts
  in the complete export.

#### Checksums

- **R3** (`export`). The export job writes exactly one checksum file per part, named
  `<part name>.sha256`, containing the SHA-256 digest of the bytes of that part.

### Implementation notes

Adds no requirement. For example, an oversized export named `partner-2026-12-23.csv` would
produce files such as `partner-2026-12-23.csv.part01` and
`partner-2026-12-23.csv.part01.sha256` (R2, R3).

### Justification

Splitting the export keeps each part within the SFTP server's file size limit (R1, G1).
Consecutive part numbers let partners reconstruct the complete export in order (R2).
Individual checksums let partners verify the integrity of each part (R3).

### Alternatives considered

- **A1. Write one export file regardless of size.** The original file-count decision in
  ADR-0021 R2 prevents delivery to partners when the export exceeds their server's limit
  (R1, G1).

## Consequences

Negative:

- Partners whose load scripts expect one order file must adapt their scripts before receiving
  split exports.
- Split exports conflict with the delivery file-count requirement of
  example/partner-contracts ADR-0007 R3.

Follow-ups:

- Have the partner-relations team approve a replacement for example/partner-contracts ADR-0007 R3
  that permits the parts required by ADR-0023 R1 and preserves the existing file-count
  requirement for exports that do not require splitting. The two rules contradict each
  other until that replacement takes effect.

## Open points

- **O1.** Should partners reconstruct the complete export by concatenating its parts, as R1
  assumes, or should each part be an independently loadable CSV file? The integration lead
  decides with the partner-relations team.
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
- [ADR-0023: Split oversized exports and write a checksum file for each part](0023-split-oversized-exports.md)

## Context

Partners load the export into their own systems with a script that picks up one file per night.

## Decision

We will write all orders of a partner and run into one export file, subject to the exception in R2.

### Rules

#### Export files

- **R1** (`export`). The export name of a partner and run is `<partner id>-<run date>.csv`.
  Each export file uses the export name. The part-naming rule of ADR-0023 R2 takes precedence
  for export parts while ADR-0023 R2 binds the change.
- **R2** (`export`). Each run writes exactly one export file per partner, whatever its size.
  This requirement gives way for exports that ADR-0023 R1 requires splitting while
  ADR-0023 R1 binds the change.
- **R3** (`export`). A run for a partner with no orders writes an export file with the header line only.

### Justification

The partners' load scripts expect one file (R2), and an empty file tells them the run happened (R3).
````

### Message to the user

ADR-0023 records the export splitting decision. ADR-0021 R1 and ADR-0021 R2 now contain exceptions for part naming and file count that apply while the corresponding new rules bind the change.

Both records are `Proposed`. Under the repository's reading guide, their rules become binding on acceptance.

Three related changes need coordination.

- **PR #140** also edits ADR-0021. Coordinate the merge to preserve its proposed UTF-8 rule, ADR-0021 R4.
- **PR #152** needs an exception in ADR-0024 R1 for split exports while ADR-0023 R3 binds the change. The two checksum requirements contradict each other for split exports until that exception is added.
- **Partner delivery contract.** The partner-relations team needs to replace the accepted `example/partner-contracts ADR-0007 R3` to permit split exports while preserving its existing file-count requirement for smaller exports. The rules contradict each other until that replacement takes effect.

I have two questions before acceptance.

- Should partners concatenate the parts before loading the export, as drafted, or should each part be an independently loadable CSV file?
- Can you confirm `@integration-lead` as the owner and approver?
