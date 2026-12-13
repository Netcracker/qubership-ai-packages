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

- **R1** (`export`). The export file of a partner and run is named `<partner id>-<run date>.csv`. When ADR-0023 R2 binds the change, it governs the names of parts of an export larger than 2 GiB.
- **R2** (`export`). Each run writes exactly one export file per partner, whatever its size. When ADR-0023 R1 binds the change, it governs exports larger than 2 GiB.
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

Some partners' SFTP servers cap a file at 2 GiB (2147483648 bytes). Partners load exports with scripts that pick up files from their SFTP servers.

## Decision

We will split an export larger than 2 GiB into parts and write a checksum file for each part.

### Terms

- **export**: the bytes of the CSV for one partner and run before splitting.
- **export name**: the name for an export given by ADR-0021 R1.
- **part**: one file containing a portion of an export.

### Rules

#### Export parts

- **R1** (`export`). When an export is larger than 2 GiB (2147483648 bytes), the job writes it as two or more parts, each at most 2 GiB, and does not write the export as a single file. Concatenating the parts in order reproduces the export bytes.
- **R2** (`export`). For an export larger than 2 GiB, the job names each part `<export name>.part<N>`, where `<N>` is its position starting at `01`, in decimal, padded to at least two digits.

#### Checksums

- **R3** (`export`). For each part of an export larger than 2 GiB, the job writes a checksum file named `<part name>.sha256` containing the SHA-256 checksum of that part.

### Justification

The size limit lets partners with capped SFTP servers receive large exports (R1). Ordered part names let recipients identify the order of the parts (R2). A checksum for each part lets recipients check each file independently (R3).

### Alternatives considered

- **A1. Write a large export as one file.** Rejected by R1: a partner's SFTP server may reject the file.

## Consequences

Negative:

- Partners' load scripts may need changes to recognize and process multiple parts.

Follow-ups:

- Coordinate with the partner-relations team to replace the one-order-file rule in example/partner-contracts ADR-0007 R3 for large exports.

## Open points

- **O1.** Should part boundaries preserve CSV rows and give each part its own header, or should concatenating the parts reproduce the export bytes as R1 assumes? The integration lead decides; the answer affects R1.
- **O2.** What format should a checksum file use for the SHA-256 value: a bare hexadecimal digest, or a digest with the part name? The integration lead decides; the answer affects R3.
````

### Message to the user

ADR-0023 is proposed. It changes ADR-0021 R1 and R2 so that they give way to the part naming and splitting rules when those rules bind. PR #140 also edits ADR-0021, so its UTF-8 rule will need to be preserved when the changes are combined.

PR #152’s proposed ADR-0024 R1 conflicts with ADR-0023 R3 for large exports. ADR-0024 R1 needs an exception for ADR-0023 R3 while that rule binds; until then, the rules contradict each other.

The accepted example/partner-contracts ADR-0007 R3 also conflicts with ADR-0023 R1 for large exports. The partner-relations team needs to replace that rule for the affected case; until then, the rules contradict each other.

Should parts preserve CSV rows and have individual headers, or should their concatenated bytes reproduce the original export? Should each checksum file contain a bare hexadecimal digest or a digest with the part name?
