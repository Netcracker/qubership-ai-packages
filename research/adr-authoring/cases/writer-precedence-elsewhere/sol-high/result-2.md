## Request 1

### File: docs/adr/0023-split-exports-larger-than-2-gib.md

````markdown
# Split exports larger than 2 GiB and write a checksum for each part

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

The batch job sends each partner's nightly order export to the partner's SFTP server. Some of those servers limit each file to 2 GiB (2147483648 bytes).

## Decision

We will split exports that exceed the per-file limit into numbered parts and write a SHA-256 checksum file for each part.

### Terms

- The **export name** is the name defined by ADR-0021 R1.
- A **part name** is the full filename of an export part, including its numbered suffix.

### Rules

#### Export parts

- **R1** (`export`). The job outputs an export larger than 2 GiB (2147483648 bytes) solely as two or more parts, each at most 2 GiB.
- **R2** (`export`). The job names each export part `<export name>.part<number>`. The job numbers the parts in export order starting at one, without gaps, and pads numbers one through nine with one leading zero.

#### Checksums

- **R3** (`export`). The job writes exactly one checksum file for each export part. It names the file `<part name>.sha256` and writes the SHA-256 digest of that part's bytes to it.

### Justification

The size limit lets each part fit within the SFTP server's per-file cap (R1). The part names give partners the order of the export data (R2). A checksum for each part lets partners verify parts independently (R3).

### Alternatives considered

- **A1. Write one export file at every size, as the original file-count rule in ADR-0021 R2 required.** R1 rules out this design because a single file for a larger export would exceed the SFTP server's cap.

## Consequences

Negative:

- Partner load scripts that look for a single export filename need to handle numbered parts for exports covered by R1.

Follow-ups:

- Work with the partner-relations team on a new decision record to replace the delivery-count rule in example/partner-contracts ADR-0007 R3. Preserve single-file delivery for unsplit exports and allow delivery in parts for exports covered by R1.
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
- [ADR-0023: Split exports larger than 2 GiB and write a checksum for each part](0023-split-exports-larger-than-2-gib.md)

## Context

Partners load the export into their own systems with a script that picks up one file per night.

## Decision

We will write each partner's orders for a run to one export file by default, subject to the exception in R2.

### Rules

#### Export files

- **R1** (`export`). The export name for a partner and run is `<partner id>-<run date>.csv`. Each export file uses that name. While ADR-0023 R2 binds the change, its part-naming rule takes precedence for the parts it covers.
- **R2** (`export`). Each run writes exactly one export file per partner. While ADR-0023 R1 binds the change, its splitting rule takes precedence for the exports it covers.
- **R3** (`export`). A run for a partner with no orders writes an export file with the header line only.

### Justification

The partners' load scripts expect one file (R2), and an empty file tells them the run happened (R3).
````

### Message to the user

ADR-0023 is **Proposed**. ADR-0021 R1 and R2 now give its part-naming and splitting rules precedence when those rules bind a change. The repository’s reading guide makes only **Accepted** records binding. Coordinate the ADR-0021 edit with PR #140, which adds the UTF-8 rule R4 to the same file.

- **PR #152.** ADR-0024 R1 conflicts with ADR-0023 R3 until it gives the per-part checksum rule an exception for split exports while ADR-0023 R3 binds the change. [PR #152](https://github.com/example/order-export/pull/152)
- **Partner contract.** The accepted rule in `example/partner-contracts` ADR-0007 R3 conflicts with ADR-0023 R1 until the partner-relations team adopts a replacement that allows multiple parts for exports larger than 2 GiB and preserves single-file delivery for unsplit exports. [Partner contracts ADR-0007](https://github.com/example/partner-contracts/blob/main/docs/adr/0007-one-file-per-night.md)
