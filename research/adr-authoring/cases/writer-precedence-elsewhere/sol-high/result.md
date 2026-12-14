## Request 1

### File: docs/adr/0023-split-exports-larger-than-2-gib.md

````markdown
# Split exports larger than 2 GiB and write a checksum for each part

## Status

Proposed

### Owner

@integration-lead

### Participants and approvers

- The integration lead, @integration-lead, approves the rules.

### Related ADRs

- [ADR-0021: Write one export file per partner and run by default](0021-one-export-file-per-run.md)
- [example/partner-contracts ADR-0007: Deliver one file per partner and night](https://github.com/example/partner-contracts/blob/main/docs/adr/0007-one-file-per-night.md)

## Context

The nightly batch job uploads each partner's order export to that partner's SFTP server. Some partners' servers cap each file at 2 GiB (2147483648 bytes).

## Decision

We will split exports that exceed the per-file limit in R1 and write a checksum file for each part.

### Terms

- The **export** is the complete CSV byte sequence for one partner and run, before splitting.
- The **export name** is the filename the export would have as a single file under ADR-0021 R1.

### Rules

#### Export parts

- **R1** (`export`). If an export exceeds 2 GiB (2147483648 bytes), the batch job writes it only as two or more nonempty parts of at most 2 GiB each. Concatenating the parts in part-number order reproduces the export byte for byte.
- **R2** (`export`). The batch job names each part `<export name>.part<number>`. It assigns consecutive decimal numbers starting at 1 in export byte order and pads single-digit numbers with a leading zero, as in `<export name>.part01` and `<export name>.part02`.

#### Part checksums

- **R3** (`export`). The batch job writes exactly one checksum file for each part. The file is named `<part name>.sha256` and contains the SHA-256 digest of that part's bytes.

### Justification

The size limit lets the batch job send large exports to partners whose SFTP servers cap individual files (R1). The numbered names identify the export and the order of its parts (R2). A checksum for each part lets a partner verify each file independently (R3).

### Alternatives considered

- **A1. Send the complete CSV in one file.** R1 rejects the single-file approach of ADR-0021 R2 for exports above the limit. An SFTP server with that limit would reject the file.

## Consequences

Negative:

- Partner load scripts that look for a single CSV by its export name need to collect the numbered parts to load an export above the limit (R1, R2).

Follow-ups:

- Coordinate with the partner-relations team on a new record that replaces the nightly order-file count rule in `example/partner-contracts` ADR-0007 R3. The replacement needs to preserve single-file delivery at or below the limit and permit delivery of the parts required by R1 above it.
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

We will write all orders of a partner and run into one export file by default.

### Rules

#### Export files

- **R1** (`export`). The export file of a partner and run is named `<partner id>-<run date>.csv` unless ADR-0023 R2 binds the change and governs that file's name.
- **R2** (`export`). Each run writes exactly one export file per partner unless ADR-0023 R1 binds the change and requires the export to be split into parts.
- **R3** (`export`). A run for a partner with no orders writes an export file with the header line only.

### Justification

The partners' load scripts expect one file (R2), and an empty file tells them the run happened (R3).
````

### Message to the user

ADR-0023 records the split, numbered filenames, and per-part SHA-256 checksums. ADR-0021 now has exceptions in R1 for part names and R2 for the file count. Each exception applies only while its corresponding ADR-0023 rule binds the change. The reading guide treats both proposals as advisory until accepted.

- The accepted `example/partner-contracts` ADR-0007 R3 conflicts with ADR-0023 R1 above 2 GiB until the partner-relations team adopts a replacement. That replacement needs to keep one order file at or below 2 GiB and permit the numbered parts above it. [Partner contract ADR-0007](https://github.com/example/partner-contracts/blob/main/docs/adr/0007-one-file-per-night.md)
- PR #152’s proposed ADR-0024 R1 conflicts with ADR-0023 R3 for split exports until it adds an exception. The exception should scope the one-checksum rule to unsplit exports while ADR-0023 R3 binds the change. [PR #152](https://github.com/example/order-export/pull/152)
- PR #140 also edits ADR-0021. Carry its UTF-8 rule forward as R4 when reconciling the two edits. [PR #140](https://github.com/example/order-export/pull/140)
