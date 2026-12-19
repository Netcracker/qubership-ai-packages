## Request 1

### File: docs/adr/0023-split-large-exports-into-parts-with-checksums.md

````markdown
# Split large exports into parts with per-part checksums

## Status

Proposed

### Owner

@integration-lead

### Participants and approvers

- Integration lead, @integration-lead: approves the rules.

### Related ADRs

- [ADR-0021: Write one export file per partner and run unless a split is required](0021-one-export-file-per-run.md)
- [example/partner-contracts ADR-0007: Deliver one file per partner and night](https://github.com/example/partner-contracts/blob/main/docs/adr/0007-one-file-per-night.md)

## Context

Some partners' SFTP servers limit each file to 2 GiB (2147483648 bytes). A nightly order export can exceed that limit.

### Goals

- **G1**. Deliver the complete nightly order export to partners whose SFTP servers impose this file size limit.

## Decision

We will split large exports into parts and write a checksum file for each part.

### Terms

- **Export name**: the name of the complete export, as specified by the naming rule of ADR-0021 R1.
- **Part**: a file the export job writes when it splits an export under R1.

### Rules

#### Export parts

- **R1** (`export`). When the export for a partner and run exceeds 2 GiB (2147483648 bytes), the export job splits its byte sequence into two or more parts, each at most 2 GiB. The parts are the only export files for that partner and run.
- **R2** (`export`). The export job names each part `<export name>.part<number>`. Part numbers start at 1 and increase by one in export byte order. The number is decimal, padded with leading zeros to at least two digits, as in `.part01`, `.part02`, and `.part100`.

#### Checksums

- **R3** (`export`). For each part of a split export, the export job writes exactly one checksum file named `<part name>.sha256`, containing the SHA-256 digest of that part.

### Justification

Splitting the export lets each part fit within the partner's SFTP file size limit (R1, G1). Sequential part numbers record the order needed to reconstruct the export (R2). A checksum for each part lets the partner check its integrity independently (R3).

### Alternatives considered

- **A1. Write one export file per partner and run regardless of size.** This was the original file-count decision of ADR-0021 R2. Partners with the file size limit cannot receive larger exports (G1). R1 excludes this option for large exports.

## Consequences

Negative:

- Partners whose load scripts expect one file per night need to adapt those scripts to process large exports (R1, R2).

Follow-ups:

- Have the partner-relations team write a new ADR replacing the file-count rule of example/partner-contracts ADR-0007 R3. The replacement should permit the parts required by example/order-export ADR-0023 R1 while that rule binds the change and retain the existing file-count requirement in all other cases.

## Open points

- **O1.** Should partners reconstruct the complete CSV by concatenating parts in numerical order, as R1 assumes, or should each part be an independently loadable CSV file? The integration lead decides with the partner-relations team. Affects R1.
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
- [ADR-0023: Split large exports into parts with per-part checksums](0023-split-large-exports-into-parts-with-checksums.md)

## Context

Partners load the export into their own systems with a script that picks up one file per night.

## Decision

We will write all orders of a partner and run into one export file unless the exception in R2 applies.

### Rules

#### Export files

- **R1** (`export`). The export file of a partner and run is named `<partner id>-<run date>.csv`. When ADR-0023 R2 binds the change, that rule takes precedence for the names of the parts it covers.
- **R2** (`export`). Each run writes exactly one export file per partner, whatever its size. When ADR-0023 R1 binds the change, that rule takes precedence for the exports it splits.
- **R3** (`export`). A run for a partner with no orders writes an export file with the header line only.

### Justification

The partners' load scripts expect one file (R2), and an empty file tells them the run happened (R3).
````

### Message to the user

ADR-0023 records the decision as `Proposed`. I added conditional exceptions to ADR-0021 R1 and R2 and updated its title and Decision section. Under the repository's reading guide, only `Accepted` records bind changes.

Three other changes need coordination.

- **PR #140** also edits ADR-0021. Preserve its proposed UTF-8 rule R4 alongside the new exceptions.
- **PR #152** proposes ADR-0024 R1, which contradicts ADR-0023 R3 for split exports. Add an exception to ADR-0024 R1 for exports covered by ADR-0023 R3 while that rule binds the change. The rules contradict each other until the exception is added.
- **example/partner-contracts ADR-0007 R3** contradicts ADR-0023 R1 for large exports. Since the partner-contracts record is accepted, the partner-relations team needs a new ADR replacing R3 in full and preserving its requirement for exports outside the exception. The contradiction persists until that replacement is accepted.

Should partners concatenate the parts to reconstruct the original CSV, as assumed in ADR-0023 R1, or should each part be an independently loadable CSV file? This open point needs resolution before acceptance.
