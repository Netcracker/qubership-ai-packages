## Request 1

### File: docs/adr/0021-one-export-file-per-run.md

````markdown
# Write one export file per partner and run, except for large exports

## Status

Proposed

### Owner

@integration-lead

### Participants and approvers

- Integration lead, @integration-lead: approves the rules.

### Related ADRs

- [example/partner-contracts ADR-0007: Deliver one file per partner and night](https://github.com/example/partner-contracts/blob/main/docs/adr/0007-one-file-per-night.md)
- [ADR-0023: Split large exports into parts with separate checksums](0023-split-large-exports-into-parts.md)

## Context

Partners load the export into their own systems with a script that picks up one file per night.

## Decision

We will write all orders of a partner and run into one export file, except where a large export is split into parts.

### Rules

#### Export files

- **R1** (`export`). The export file of a partner and run is named `<partner id>-<run date>.csv`. While ADR-0023 R2 binds the change, its naming rule takes precedence for parts of a large export.
- **R2** (`export`). Each run writes exactly one export file per partner, whatever its size. While ADR-0023 R1 binds the change, its splitting rule takes precedence for a large export.
- **R3** (`export`). A run for a partner with no orders writes an export file with the header line only.

### Justification

The partners' load scripts expect one file (R2), and an empty file tells them the run happened (R3).
````

### File: docs/adr/0023-split-large-exports-into-parts.md

````markdown
# Split large exports into parts with separate checksums

## Status

Proposed

### Owner

TBD

### Participants and approvers

- Integration lead, @integration-lead: approves the rules.

### Related ADRs

- [ADR-0021: Write one export file per partner and run, except for large exports](0021-one-export-file-per-run.md)
- [example/partner-contracts ADR-0007: Deliver one file per partner and night](https://github.com/example/partner-contracts/blob/main/docs/adr/0007-one-file-per-night.md)

## Context

Some partners' SFTP servers cap a file at 2 GiB (2147483648 bytes). Partners' existing load scripts pick up one file per night. The order-file count is also governed by example/partner-contracts ADR-0007 R3.

### Goals

- **G1**. Let partners whose SFTP servers cap a file at 2 GiB receive large exports.

## Decision

We will split exports larger than 2 GiB into parts and give each part a separate checksum file.

### Terms

- **export**: the complete byte sequence of orders for one partner and run before splitting.
- **export name**: the name the export would have as one file.
- **part**: a file containing a consecutive portion of a split export.

### Rules

#### Export parts

- **R1** (`export`). For an export larger than 2 GiB (2147483648 bytes), the job writes two or more parts, each at most 2 GiB. Concatenating the parts in order produces the complete export.
- **R2** (`export`). For an export larger than 2 GiB, the job names its parts `<export name>.part01`, `<export name>.part02`, and so on, using consecutive decimal numbers starting at 01 and at least two digits per number.

#### Checksums

- **R3** (`export`). For each part of an export larger than 2 GiB, the job writes a checksum file named `<part name>.sha256` containing the SHA-256 checksum of that part.

### Justification

Splitting limits the size of each transferred part (R1, G1). Numbered names identify the order in which to reassemble the export (R2). A separate checksum lets a partner verify each part (R3).

### Alternatives considered

- **A1. Write every export as one file.** A large export can exceed a partner's SFTP file-size cap (R1, G1).

## Consequences

Negative:

- Partners' load scripts may need changes to recognize and reassemble parts. This permits delivery of exports that exceed the server's file-size cap (R1, G1).

Follow-ups:

- Coordinate with the partner-relations team to replace example/partner-contracts ADR-0007 R3 with rules that permit split exports and retain the intended behavior for other exports.

## Open points

- **O1.** Should part boundaries be unrestricted byte boundaries, or must they fall between CSV records? The integration lead decides; this affects R1.
````

### Message to the user

ADR-0023 records the split and per-part checksums. I also updated ADR-0021 R1 and ADR-0021 R2 with conditional exceptions and adjusted its title and decision.

The proposed records do not bind changes under the repository’s default guide. Before the split can be implemented consistently with the accepted partner contract, the partner-relations team needs to replace example/partner-contracts ADR-0007 R3 with rules that permit split exports and cover the remaining cases. Until then, that rule and ADR-0023 R1 contradict each other for large exports.

PR #152’s proposed ADR-0024 R1 also contradicts ADR-0023 R3 for split exports. If PR #152 merges, ADR-0024 R1 needs a conditional exception pointing to ADR-0023 R3.

Who should own ADR-0023? Should parts end at CSV record boundaries, or may they split at any byte? Coordinate the ADR-0021 edits with PR #140, which also changes that file.
