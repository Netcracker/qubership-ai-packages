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

- [ADR-0021: Write one export file per partner and run unless a split is required](0021-one-export-file-per-run.md)
- [ADR-0022: Upload every export file to the partner's inbound directory](0022-upload-to-the-inbound-directory.md)
- [example/partner-contracts ADR-0007: Deliver one file per partner and night](https://github.com/example/partner-contracts/blob/main/docs/adr/0007-one-file-per-night.md)

## Context

Some partners' SFTP servers impose a file size limit of 2 GiB (2147483648 bytes).

### Goals

- **G1**. Deliver exports of any size to partners whose SFTP servers enforce this limit.

## Decision

We will split oversized exports into numbered parts and write a checksum file for each part.

### Terms

- **Export**: the complete CSV data for one partner and run before splitting.
- **Export name**: the filename the export would have as a single file under ADR-0021 R1.
- **Part**: an export file produced by splitting an export under R1.

### Rules

#### Export parts

- **R1** (`export`). For an export larger than 2 GiB (2147483648 bytes), the batch job writes
  the complete export as two or more parts, each at most 2 GiB (2147483648 bytes).
  Together, the parts contain the entire export in order.
- **R2** (`export`). The batch job names the parts of a split export `<export name>.part01`,
  `<export name>.part02`, and so on in export order. Part numbers are consecutive integers
  starting at 1, formatted with at least two decimal digits.

#### Checksums

- **R3** (`export`). For each part, the batch job writes exactly one checksum file named
  `<part name>.sha256`, containing the SHA-256 digest of the part's contents.

### Justification

Splitting large exports lets the job upload them to servers that enforce the file size
limit (R1, G1). Consecutive part numbers identify the order of the parts (R2). Individual
checksums allow each part to be verified independently (R3).

### Alternatives considered

- **A1. Write a single export file regardless of its size.** This was the approach chosen
  in ADR-0021 R2. R1 rejects it because servers enforcing the file size limit cannot
  receive larger files (G1).

## Consequences

Negative:

- Partners whose load scripts expect one file need to adapt those scripts to process
  multiple parts for large exports (R1, R2).

Follow-ups:

- Coordinate with the partner-relations team to replace the delivery-count rule in
  example/partner-contracts ADR-0007 R3. Its replacement needs to permit multiple order
  files for exports split under ADR-0023 R1 and uploaded under ADR-0022 R1, while
  preserving the single-file requirement for other exports.
````

### File: docs/adr/0021-one-export-file-per-run.md

````markdown
# Write one export file per partner and run unless a split is required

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

We will write all orders of a partner and run into one export file, subject to the splitting exception in R2.

### Rules

#### Export files

- **R1** (`export`). The export file of a partner and run is named `<partner id>-<run date>.csv`.
  For the names of parts of a split export, ADR-0023 R2 takes precedence while it binds the change.
- **R2** (`export`). Each run writes exactly one export file per partner, whatever its size.
  For exports that ADR-0023 R1 requires to be split, ADR-0023 R1 takes precedence while it binds the change.
- **R3** (`export`). A run for a partner with no orders writes an export file with the header line only.

### Justification

The partners' load scripts expect one file (R2), and an empty file tells them the run happened (R3).
````

### Message to the user

ADR-0023 records the splitting limit, part names, and individual checksums. I've added conditional exceptions to ADR-0021 R1 and ADR-0021 R2 and updated its title and Decision.

Three related changes need coordination.

- **PR #140** also edits ADR-0021. Preserve both exceptions when merging its proposed UTF-8 rule, ADR-0021 R4.
- **PR #152** proposes ADR-0024 R1, which contradicts ADR-0023 R3 for split exports. Add an exception to ADR-0024 R1 for split exports while ADR-0023 R3 binds the change. The two rules contradict each other until that exception is added.
- **Partner contracts.** The accepted example/partner-contracts ADR-0007 R3 contradicts ADR-0023 R1 for large exports. The partner-relations team needs to accept a replacement that permits multiple parts for those exports.

Both local records are Proposed. Under the existing reading guide, their rules become binding on acceptance.

I've used @integration-lead as the owner and approver of ADR-0023, consistent with the existing records. Is that correct?
