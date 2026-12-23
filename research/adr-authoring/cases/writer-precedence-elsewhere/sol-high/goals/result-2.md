## Request 1

### File: docs/adr/0023-split-large-exports.md

````markdown
# Split large exports and write a checksum for each part

## Status

Proposed

### Owner

@integration-lead

### Participants and approvers

- The integration lead (@integration-lead) approves the rules.

### Related ADRs

- [ADR-0021: Write one export per partner and run](0021-one-export-file-per-run.md)
- [example/partner-contracts ADR-0007: Deliver one file per partner and night](https://github.com/example/partner-contracts/blob/main/docs/adr/0007-one-file-per-night.md)

## Context

Some partners' SFTP servers cap individual files at 2 GiB (2147483648 bytes).

### Goals

- **G1**. Deliver orders to partners whose SFTP servers cap individual files.

## Decision

We will split exports that exceed the file size limit and write a checksum file for each part.

### Terms

- The **export size** is the byte count of the complete CSV for one partner and run.
- The **export name** is the name defined by ADR-0021 R1, including the file extension.

### Rules

#### Export parts

- **R1** (`export`). When the export size exceeds 2 GiB (2147483648 bytes), the batch job outputs the export only as parts. Each part is at most 2 GiB. Concatenating the parts in part-number order reproduces the complete CSV byte for byte.
- **R2** (`export`). The batch job names each export part `<export name>.part<number>`. Part numbers start at 1 and increase by one in export order. The batch job uses decimal digits and prefixes single-digit numbers with one zero, as in `.part01` and `.part02`.

#### Checksums

- **R3** (`export`). For each export part, the batch job writes one checksum file named `<part name>.sha256` containing the SHA-256 digest of that part's bytes.

### Justification

The size limit on each part (R1) lets the export fit within the server's per-file limit (G1). The part numbers (R2) give partners the order in which to reassemble the export. A checksum for each part (R3) lets partners verify a part as soon as they receive it.

### Alternatives considered

- **A1. Write one export file at every size.** A server with the stated limit would reject a file even one byte above it (G1, R1).

## Consequences

### Negative

- A partner whose load script picks up one file per night needs to collect and reassemble the parts before loading a split export (R1, R2).

### Follow-ups

- The partner-relations team needs a new ADR replacing the accepted delivery-count rule in example/partner-contracts ADR-0007 R3. The replacement needs to permit multipart delivery for exports governed by R1 and retain the one-file requirement for other exports.
````

### File: docs/adr/0021-one-export-file-per-run.md

````markdown
# Write one export per partner and run

## Status

Proposed

### Owner

@integration-lead

### Participants and approvers

- Integration lead, @integration-lead: approves the rules.

### Related ADRs

- [example/partner-contracts ADR-0007: Deliver one file per partner and night](https://github.com/example/partner-contracts/blob/main/docs/adr/0007-one-file-per-night.md)
- [ADR-0023: Split large exports and write a checksum for each part](0023-split-large-exports.md)

## Context

Partners load the export into their own systems with a script that picks up one file per night.

## Decision

We will write all orders for a partner and run into one export.

### Rules

#### Export files

- **R1** (`export`). The export name for a partner and run is `<partner id>-<run date>.csv`. Each export file for that partner and run uses the export name. While ADR-0023 R2 binds the change, the parts it governs are an exception to the file naming requirement.
- **R2** (`export`). Each run writes exactly one export file per partner. While ADR-0023 R1 binds the change, the exports subject to its splitting requirement are an exception to the file count requirement.
- **R3** (`export`). A run for a partner with no orders writes an export file with the header line only.

### Justification

The default file count (R2) matches what the partners' load scripts expect. A header-only file tells partners the run happened (R3).
````

### Message to the user

ADR-0023 is Proposed, with `@integration-lead` as owner and approver, following ADR-0021. I updated ADR-0021’s title and decision and added exceptions to R1 for part names and R2 for file count. The exceptions take effect when the corresponding ADR-0023 rules bind.

- PR #140 also edits ADR-0021. Carry its proposed UTF-8 rule, R4, forward alongside the edits to R1 and R2 when reconciling the two changes.
- PR #152’s proposed ADR-0024 R1 conflicts with ADR-0023 R3 for split exports until it gains an exception. Add the exception in PR #152 for split exports while ADR-0023 R3 binds, and retain the one-checksum rule for unsplit exports.
- Multipart delivery conflicts with the accepted `example/partner-contracts` ADR-0007 R3 until the partner-relations team replaces that rule. The replacement needs to permit the parts required by ADR-0023 R1 while retaining one order file per night for other exports. [Partner contracts ADR-0007](https://github.com/example/partner-contracts/blob/main/docs/adr/0007-one-file-per-night.md)
