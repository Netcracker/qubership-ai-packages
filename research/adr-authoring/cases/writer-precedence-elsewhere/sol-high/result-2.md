## Request 1

### File: docs/adr/0023-split-large-exports.md

````markdown
# Split exports larger than 2 GiB and write a checksum file for each part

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

Some partners' SFTP servers limit individual files to 2 GiB (2147483648 bytes).

### Goals

- **G1**. Allow partners whose SFTP servers enforce this limit to receive their complete nightly exports.

## Decision

We will split exports larger than 2 GiB into numbered parts and write a checksum file for each part.

### Terms

- **Export**: the complete CSV data for a partner and run, before splitting.
- **Export name**: the filename specified by ADR-0021 R1.
- **Part**: an export file containing a portion of a split export.

### Rules

#### Export parts

- **R1** (`export`). When an export exceeds 2 GiB (2147483648 bytes), the job writes it exclusively as two or more parts, each at most 2 GiB. Concatenating the parts in numerical order reproduces the complete export byte for byte.
- **R2** (`export`). The job names each part `<export name>.part<part number>`. Part numbers follow the order of the export data, starting at `01` and increasing consecutively, with leading zeros to reach a minimum of two decimal digits.

#### Checksums

- **R3** (`export`). The job writes exactly one checksum file for each part, named `<part name>.sha256`, containing the SHA-256 digest of that part's bytes.

### Justification

Limiting the size of each part accommodates the partners' SFTP file size limit (R1, G1). Consecutive part numbers identify the order in which partners can reconstruct the export (R2). Individual checksums let partners verify the integrity of each part independently (R3).

### Alternatives considered

- **A1. Write one export file regardless of its size.** Rejected by R1 because partners whose SFTP servers enforce the limit cannot receive larger exports (G1).

## Consequences

Negative:

- Partners with load scripts that expect a single CSV file need to support multipart exports (R1, R2).
- Partners need to verify a separate checksum for each part (R3).

Follow-ups:

- The partner-relations team needs to replace example/partner-contracts ADR-0007 R3 through a new ADR in its repository. The replacement must preserve the one-file requirement for deliveries except where example/order-export ADR-0023 R1 binds the change and requires parts. The rules contradict each other for large exports until the replacement takes effect.

## Open points

- **O1.** R1 assumes that partners concatenate the parts to reconstruct the export. Should partners reconstruct the original byte sequence, or should each part be an independently readable CSV file with its own header and complete records? The integration lead decides with the partner-relations team.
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
- [ADR-0023: Split exports larger than 2 GiB and write a checksum file for each part](0023-split-large-exports.md)

## Context

Partners load the export into their own systems with a script that picks up one file per night.

## Decision

We will write all orders of a partner and run into one export file, subject to the exception in R2.

### Rules

#### Export files

- **R1** (`export`). The export file of a partner and run is named `<partner id>-<run date>.csv`, except for part names required by ADR-0023 R2 while that rule binds the change. This pattern defines the export name for ADR-0023 R2.
- **R2** (`export`). Each run writes exactly one export file per partner, whatever its size, except where ADR-0023 R1 binds the change and requires the export to be split.
- **R3** (`export`). A run for a partner with no orders writes an export file with the header line only.

### Justification

The partners' load scripts expect one file (R2), and an empty file tells them the run happened (R3).
````

### Message to the user

ADR-0023 records the size limit, part naming, and individual checksums. I've added conditional exceptions to ADR-0021 R1 and ADR-0021 R2, and adjusted its title and Decision.

Three related changes need coordination.

- PR #140 also edits ADR-0021. Preserve its proposed UTF-8 rule, ADR-0021 R4, when integrating the changes.
- PR #152 needs an exception to ADR-0024 R1 for multipart exports while ADR-0023 R3 binds the change. The checksum rules contradict each other for multipart exports until that exception is added.
- The partner-relations team needs to replace the accepted `example/partner-contracts ADR-0007 R3` through a new ADR to accommodate multipart delivery.

Both local records are Proposed. Under the existing reading guide, the new rules and their exceptions take effect upon acceptance.

Should partners concatenate the parts to reconstruct the original CSV, or should each part be an independently readable CSV?

I've assumed that @integration-lead owns and approves ADR-0023, following the existing records. Is that correct?
