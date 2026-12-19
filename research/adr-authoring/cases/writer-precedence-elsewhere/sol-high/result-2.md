## Request 1

### File: docs/adr/0023-split-oversized-exports.md

````markdown
# Split exports larger than 2 GiB into parts with individual checksums

## Status

Proposed

### Owner

@integration-lead

### Participants and approvers

- Integration lead, @integration-lead: approves the rules.

### Related ADRs

- [ADR-0021: Write one export file per partner and run by default](0021-one-export-file-per-run.md)
- [example/partner-contracts ADR-0007: Deliver one file per partner and night](https://github.com/example/partner-contracts/blob/main/docs/adr/0007-one-file-per-night.md)

## Context

Some partners' SFTP servers limit each file to 2 GiB (2147483648 bytes).

### Goals

- **G1**. Deliver exports of any size to partners whose SFTP servers enforce this limit.

## Decision

We will split oversized exports into individually named parts and provide a checksum file for each part.

### Terms

- **Export name**: the name defined by ADR-0021 R1.
- **Export size**: the size in bytes of the serialized export before splitting.
- **Part**: an export file produced by splitting an export under R1.

### Rules

#### Export files

- **R1** (`export`). When the export size exceeds 2 GiB (2147483648 bytes), the export job writes the export as two or more parts, each at most 2 GiB.
- **R2** (`export`). The export job names the parts in export order as `<export name>.part01`, `<export name>.part02`, and so on. Part numbers are consecutive decimal integers starting at 1, padded with leading zeros to a minimum of two digits.

#### Checksums

- **R3** (`export`). For each part, the export job writes exactly one checksum file named `<part name>.sha256` containing the SHA-256 digest of that part's bytes.

### Justification

Limiting the size of each part allows the export files to fit within the partners' SFTP file-size limit (R1, G1). Sequential names identify the order of the parts (R2). Individual checksums let partners verify each part's integrity independently (R3).

### Alternatives considered

- **A1. Write a single export file for every run.** This was the original choice about file count in ADR-0021 R2. Servers with the file-size limit would reject oversized exports (R1, G1).

## Consequences

Negative:

- Partners whose load scripts expect a single export file need to adapt their scripts to consume split exports (R1, R2).

Follow-ups:

- Ask the partner-relations team to adopt a new ADR replacing the delivery-count rule in example/partner-contracts ADR-0007 R3. The replacement must permit the delivery of multiple parts for exports split under R1 and preserve the existing delivery count for other exports. The rules conflict until that replacement takes effect.
````

### File: docs/adr/0021-one-export-file-per-run.md

````markdown
# Write one export file per partner and run by default

## Status

Proposed

### Owner

@integration-lead

### Participants and approvers

- Integration lead, @integration-lead: approves the rules.

### Related ADRs

- [example/partner-contracts ADR-0007: Deliver one file per partner and night](https://github.com/example/partner-contracts/blob/main/docs/adr/0007-one-file-per-night.md)
- [ADR-0023: Split exports larger than 2 GiB into parts with individual checksums](0023-split-oversized-exports.md)

## Context

Partners load the export into their own systems with a script that picks up one file per night.

## Decision

We will write all orders of a partner and run into one export file, subject to the exception in R2.

### Rules

#### Export files

- **R1** (`export`). The export name of a partner and run is `<partner id>-<run date>.csv`. An export file uses the export name except when the part naming rule of ADR-0023 R2 binds the change and applies to that file.
- **R2** (`export`). Each run writes exactly one export file per partner, whatever its size. While ADR-0023 R1 binds the change, runs that meet its splitting condition follow that rule.
- **R3** (`export`). A run for a partner with no orders writes an export file with the header line only.

### Justification

The partners' load scripts expect one file (R2), and an empty file tells them the run happened (R3).
````

### Message to the user

Added proposed ADR-0023 and amended the naming and file-count rules (R1 and R2) of ADR-0021. I also adjusted its title and Decision section. The exceptions take effect when the corresponding ADR-0023 rules bind a change.

Three related changes need coordination.

- **PR #140.** Preserve its UTF-8 rule R4 when merging the edits to ADR-0021.
- **PR #152.** Amend ADR-0024 R1 to defer to ADR-0023 R3 for split exports while that rule binds the change. Adjust its title and Decision section accordingly. The checksum rules conflict until the exception is added.
- **Partner contracts.** Ask the partner-relations team to replace the accepted rule in `example/partner-contracts` ADR-0007 R3, permitting multiple order files for split exports. The delivery requirements conflict until that replacement takes effect.

Should `@integration-lead` also own and approve ADR-0023?
