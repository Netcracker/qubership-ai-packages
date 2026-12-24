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

Some partners' SFTP servers reject files larger than 2 GiB (2147483648 bytes).

### Goals

- **G1**. Let partners receive their complete nightly export within the file size limit of their SFTP servers.

## Decision

We will split oversized exports into numbered parts and provide a checksum file for each part.

### Terms

- **export**: the complete CSV content for one partner and run, before splitting.
- **export name**: the name defined by ADR-0021 R1.
- **part**: an export file produced by splitting an export.

### Rules

#### Export parts

- **R1** (`export`). When an export exceeds 2 GiB (2147483648 bytes), the job writes it as two or more
  parts of at most 2 GiB each. Concatenating the parts in order reproduces the export byte for byte.
- **R2** (`export`). The job names each part `<export name>.part<number>`, where the number is its
  position in the export, starting at 1 and written in decimal with at least two digits.

#### Checksums

- **R3** (`export`). The job writes exactly one checksum file per part, named `<part name>.sha256`,
  containing the SHA-256 digest of that part's bytes.

### Justification

Splitting oversized exports keeps each part within the SFTP server's file size limit (R1, G1).
Sequential part numbers let partners reconstruct the export in order (R2). A separate checksum
lets a partner verify the integrity of each part independently (R3).

### Alternatives considered

- **A1. Deliver the entire export in one file regardless of size.** Rejected by R1 because partners
  with the file size limit cannot receive oversized exports (G1).

## Consequences

Negative:

- Partners whose load scripts expect one export file must adapt their scripts to process multipart
  exports (R1). This lets them receive exports that exceed their SFTP servers' file size limit.

Follow-ups:

- Coordinate with the partner-relations team on a replacement for
  example/partner-contracts ADR-0007 R3 that permits multipart delivery under ADR-0023 R1 and
  preserves the existing delivery requirement outside that case.

## Open points

- **O1.** Should parts reproduce the original export when concatenated, as R1 assumes, or should
  each part be an independently loadable CSV file with its own header? The integration lead
  decides.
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

We will write all orders of a partner and run into one export file, subject to the splitting
exception in R2.

### Rules

#### Export files

- **R1** (`export`). The export name of a partner and run is `<partner id>-<run date>.csv`.
  The export file has that name. While ADR-0023 R2 binds the change, its naming rule takes
  precedence for export parts.
- **R2** (`export`). Each run writes exactly one export file per partner, whatever its size.
  While ADR-0023 R1 binds the change, its splitting rule takes precedence in the case it covers.
- **R3** (`export`). A run for a partner with no orders writes an export file with the header line only.

### Justification

The partners' load scripts expect one file (R2), and an empty file tells them the run happened (R3).
````

### Message to the user

ADR-0023 records the size limit, sequential part names, and per-part checksums. ADR-0021 R1 and ADR-0021 R2 now contain exceptions that take effect when the corresponding new rules bind a change.

Three related changes need coordination:

- **PR #140** also edits ADR-0021. Coordinate the merge to preserve its proposed UTF-8 rule, ADR-0021 R4, alongside these exceptions.
- **PR #152** proposes ADR-0024 R1, which contradicts ADR-0023 R3 for split exports. Its one-checksum rule needs an exception for multipart exports while ADR-0023 R3 binds the change.
- **Partner contracts.** The accepted example/partner-contracts ADR-0007 R3 contradicts ADR-0023 R1 for multipart delivery until the partner-relations team accepts a replacement that permits it.

Should parts reproduce the original export when concatenated, or should each be an independently loadable CSV file with its own header? The proposal assumes concatenation. This question and the required approval keep ADR-0023 in `Proposed` status.
