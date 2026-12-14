## Request 1

### File: docs/adr/0023-split-large-exports.md

````markdown
# Split exports larger than 2 GiB and checksum each part

## Status

Proposed

### Owner

@integration-lead

### Participants and approvers

- The integration lead (@integration-lead) approves the rules.

### Related ADRs

- [ADR-0021: Write one export file per partner and run by default](0021-one-export-file-per-run.md)
- [example/partner-contracts ADR-0007: Deliver one file per partner and night](https://github.com/example/partner-contracts/blob/main/docs/adr/0007-one-file-per-night.md)

## Context

The nightly batch job uploads each partner's order export to that partner's SFTP server. Some partners' servers cap each file at 2 GiB (2147483648 bytes).

## Decision

We will split exports that exceed the file size limit into numbered parts and write a SHA-256 checksum file for each part.

### Terms

- The **unsplit export** is the complete CSV byte sequence for one partner and run.
- The **export name** is the base filename defined by the naming rule in ADR-0021 R1.

### Rules

#### Export parts

- **R1** (`export`). When the unsplit export exceeds 2 GiB (2147483648 bytes), the batch job writes it as two or more parts. The parts are the only export files for that partner and run, and each is at most 2 GiB. Concatenating the parts in part number order reproduces the unsplit export byte for byte.
- **R2** (`export`). The batch job names each part `<export name>.part<part number>`. Part numbers are consecutive decimal integers starting at `01`. Numbers below ten have one leading zero, so the suffixes start with `.part01`, `.part02`, and continue past `.part99` to `.part100`.

#### Checksum files

- **R3** (`export`). For each part of a split export, the batch job writes exactly one checksum file named `<part name>.sha256` containing the SHA-256 digest of that part's bytes.

### Justification

Splitting lets each part fit within the SFTP file size limit (R1). Part numbers give partners the order in which to reassemble the export (R2). Separate checksums let partners verify each part as soon as they receive it (R3).

### Alternatives considered

- **A1. Write one CSV even when the export exceeds the SFTP file size limit.** R1 rules out this option because servers with that limit would reject the file. For oversized exports, this reverses the file count decision in ADR-0021 R2.

## Consequences

### Negative

- For oversized exports, partner load scripts that pick up one file per night need to handle multiple parts (R1, R2).

### Follow-ups

- The partner-relations team needs a successor ADR that replaces the order file count rule in example/partner-contracts ADR-0007 R3. The replacement needs to require one order file per partner and night for exports at or below the limit in R1 and permit numbered parts for larger exports.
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
- [ADR-0023: Split exports larger than 2 GiB and checksum each part](0023-split-large-exports.md)

## Context

Partners load the export into their own systems with a script that picks up one file per night.

## Decision

We will write all orders of a partner and run into one export file by default.

### Rules

#### Export files

- **R1** (`export`). The export name for a partner and run is `<partner id>-<run date>.csv`. The export file uses that name. While ADR-0023 R2 binds the change, its part naming rule takes precedence for the filenames of the parts it governs.
- **R2** (`export`). Each run writes exactly one export file per partner. While ADR-0023 R1 binds the change, its split rule takes precedence for the file count of exports it requires splitting.
- **R3** (`export`). A run for a partner with no orders writes an export file with the header line only.

### Justification

The partners' load scripts expect one file (R2), and an empty file tells them the run happened (R3).
````

### Message to the user

ADR-0023 is proposed. The draft specifies byte-for-byte reassembly and uses at least two digits for part numbers. ADR-0021’s title and decision now describe the one-file default, and R1 and R2 give way for split exports when the corresponding ADR-0023 rules bind. The reading guide makes `Accepted` records binding.

- PR #140 also edits ADR-0021. Carry its UTF-8 rule forward when combining the edits. Splitting at UTF-8 character boundaries can satisfy both proposals.
- ADR-0024 R1 in PR #152 needs an exception for split exports while ADR-0023 R3 binds the change. Until that exception is added, the checksum rules contradict each other for split exports.
- The accepted `example/partner-contracts` ADR-0007 R3 conflicts with ADR-0023 R1 for oversized exports. The partner-relations team needs to replace R3 in a successor ADR that preserves one order file per partner and night for exports at or below 2 GiB (2147483648 bytes) and allows numbered parts above that limit.
