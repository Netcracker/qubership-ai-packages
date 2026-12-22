## Request 1

### File: docs/adr/0021-one-export-file-per-run.md

````markdown
# Write export files for each partner and run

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

- **R1** (`export`). The export file of a partner and run is named `<partner id>-<run date>.csv`. While ADR-0023 R2 binds the change, its naming rule applies to parts of exports larger than 2 GiB.
- **R2** (`export`). Each run writes exactly one export file per partner, whatever its size. While ADR-0023 R1 binds the change, its splitting rule applies to exports larger than 2 GiB.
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

- [ADR-0021: Write export files for each partner and run](0021-one-export-file-per-run.md)
- [example/partner-contracts ADR-0007: Deliver one file per partner and night](https://github.com/example/partner-contracts/blob/main/docs/adr/0007-one-file-per-night.md)

## Context

Some partners' SFTP servers cap a file at 2 GiB (2147483648 bytes). Partners use scripts to load their nightly exports. The delivery count is governed by example/partner-contracts ADR-0007 R3.

### Goals

- **G1**. Let partners with a 2 GiB file limit receive large exports.

## Decision

We will split exports larger than 2 GiB into numbered parts and provide a checksum file for each part.

### Terms

- **Export**: the complete byte sequence of orders for one partner and run, before splitting.
- **Export name**: the filename the export would have under ADR-0021 R1 before splitting.
- **Part**: a file containing a segment of a split export.

### Rules

#### Export parts

- **R1** (`export`). When an export is larger than 2 GiB (2147483648 bytes), the job writes it as multiple parts, each at most 2 GiB. Concatenating the parts in numeric order reproduces the export.
- **R2** (`export`). For an export larger than 2 GiB, the job names its parts `<export name>.part01`, `<export name>.part02`, and so on, using consecutive decimal numbers starting at 01 and at least two digits.

#### Checksums

- **R3** (`export`). For each part of an export larger than 2 GiB, the job writes a checksum file named `<part name>.sha256` containing the SHA-256 checksum of that part.

### Justification

The part size limit lets a partner with a 2 GiB file limit receive a large export (G1, R1). Numbered names let the recipient order the parts for reconstruction (R2). A checksum for each part lets the recipient check each file independently (R3).

### Alternatives considered

- **A1. Upload the large export as one file.** A server with a 2 GiB file limit cannot accept it (G1, R1).

## Consequences

Negative:

- Partners must adapt load scripts that expect one file per night to handle parts (R1, R2). This lets partners with a 2 GiB file limit receive large exports (G1).

Follow-ups:

- Ask the partner-relations team to replace example/partner-contracts ADR-0007 R3 so its delivery count accommodates R1. The replacement also needs to preserve the intended count for exports that are not split.

## Open points

- **O1.** Should parts contain consecutive bytes of the export, as R1 assumes, or must each part be a separately loadable CSV with its own header? The integration lead decides; this affects R1.
- **O2.** What format should the checksum file use: a bare hexadecimal digest, or a digest and filename in a standard checksum-file format? The integration lead decides; this affects R3.
````

### Message to the user

ADR-0023 proposes the split and per-part checksums. ADR-0021 R1 and R2 have conditional exceptions for the naming and splitting rules; its title and decision have been updated to reflect them.

The proposal conflicts with accepted `example/partner-contracts` ADR-0007 R3. The partner-relations team needs to replace that rule, preserving the intended behavior for exports that are not split. Until the replacement takes effect, the rules contradict each other for large exports.

PR #152’s proposed ADR-0024 R1 also conflicts with ADR-0023 R3: it requires one checksum file per partner and run. Please coordinate an exception in ADR-0024 R1 for ADR-0023 R3 while that rule binds. The rules contradict each other until that exception is added. PR #140 also edits ADR-0021, so its UTF-8 rule will need to be retained when the changes are reconciled.

Should each part contain consecutive bytes of the export, or should each be a separately loadable CSV with its own header? Should checksum files contain a bare hexadecimal digest or a digest and filename in a standard checksum-file format? These open points keep ADR-0023 Proposed.
