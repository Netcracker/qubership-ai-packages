## Request 1

### File: docs/adr/0023-split-oversized-exports.md

````markdown
# Split oversized exports and write a checksum for each part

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

Some partners' SFTP servers cap individual files at 2 GiB (2147483648 bytes). A nightly export can exceed that limit.

## Decision

We will split exports larger than 2 GiB into numbered parts and write a SHA-256 checksum file for each part.

### Terms

- **Export name** means the filename the export would have as a single file under ADR-0021 R1.

### Rules

#### Export parts

- **R1** (`export`). When a partner's export exceeds 2 GiB (2147483648 bytes), the exporter writes the export as two or more nonempty parts of at most 2 GiB each. The parts are the only export files for that partner and run. Concatenating them in part-number order reproduces the export byte for byte.
- **R2** (`export`). The exporter appends `.part` and the part number to the export name. Part numbers start at 1, increase by one in export order, and use at least two decimal digits, with a leading zero where needed. The names begin with `<export name>.part01` and `<export name>.part02`.

#### Checksums

- **R3** (`export`). For each export part, the exporter writes exactly one checksum file named `<part name>.sha256` containing the SHA-256 digest of that part's bytes.

### Justification

The part size fits the SFTP file limit (R1). The filenames identify the export and give partners the order in which to assemble it (R2). A checksum for each part lets partners identify which part failed verification (R3).

### Alternatives considered

- **A1. Write one export file at every size.** R1 rejects this application of the file-count rule in ADR-0021 R2 because an oversized file exceeds the SFTP server's limit.
- **A2. Write a single checksum for the complete split export.** R3 rejects this design because a single digest cannot identify which part failed verification.

## Consequences

Negative:

- For exports split under R1, partner load scripts that expect a single file need to assemble the parts before loading the orders.

Follow-ups:

- Coordinate with the partner-relations team on a successor to the nightly file-count rule in `example/partner-contracts` ADR-0007 R3 that accommodates multipart delivery under R1.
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
- [ADR-0023: Split oversized exports and write a checksum for each part](0023-split-oversized-exports.md)

## Context

Partners load the export into their own systems with a script that picks up one file per night.

## Decision

We will write all orders of a partner and run into one export file by default.

### Rules

#### Export files

- **R1** (`export`). The export file of a partner and run is named `<partner id>-<run date>.csv`. While ADR-0023 R2 binds the change, export part names follow ADR-0023 R2.
- **R2** (`export`). Each run writes exactly one export file per partner, whatever its size. While ADR-0023 R1 binds the change, the export file count for an export it requires the exporter to split follows ADR-0023 R1.
- **R3** (`export`). A run for a partner with no orders writes an export file with the header line only.

### Justification

The partners' load scripts expect one file (R2), and an empty file tells them the run happened (R3).
````

### Message to the user

ADR-0023 is `Proposed`. It specifies that parts reassemble byte for byte and that part numbers use at least two digits. ADR-0021 R1 and R2 now contain exceptions for part names and file count while the corresponding ADR-0023 rules bind. Coordinate the merge with PR #140 so its UTF-8 rule R4 lands alongside those exceptions.

PR #152's ADR-0024 R1 conflicts with ADR-0023 R3 for split exports until ADR-0024 R1 makes an exception for per-part checksums while ADR-0023 R3 binds.

The accepted `example/partner-contracts` ADR-0007 R3 conflicts with ADR-0023 R1 for oversized exports until the partner-relations team replaces R3 through a new ADR. The replacement should require one order file for an unsplit export and permit multipart delivery for exports that `example/order-export` ADR-0023 R1 requires the exporter to split.
