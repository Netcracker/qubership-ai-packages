## Request 1

### File: docs/adr/0023-split-exports-larger-than-2-gib.md

````markdown
# Split exports larger than 2 GiB into parts with individual checksums

## Status

Proposed

### Owner

@integration-lead

### Participants and approvers

- Integration lead @integration-lead approves the rules.

### Related ADRs

- [ADR-0021: Write one export file per partner and run unless the export is split](0021-one-export-file-per-run.md)
- [example/partner-contracts ADR-0007: Deliver one file per partner and night](https://github.com/example/partner-contracts/blob/main/docs/adr/0007-one-file-per-night.md)

## Context

Some partners' SFTP servers cap each file at 2 GiB (2147483648 bytes). A nightly order export can exceed that limit.

### Goals

- **G1**. Let partners receive their complete nightly order export on SFTP servers with that file size limit.

## Decision

We will split exports that exceed the SFTP file size limit into numbered parts and write a SHA-256 checksum file for each part.

### Terms

- The **complete export** is the full CSV byte sequence for one partner and run before any split.
- The **export name** is the filename of the complete export under the naming rule in ADR-0021 R1.

### Rules

#### Export parts

- **R1** (`export`). For a complete export larger than 2 GiB (2147483648 bytes), the export job produces the order files for delivery exclusively as two or more parts. Each part is at most 2 GiB. Together the parts contain the complete export in its original order.
- **R2** (`export`). For an export split under R1, the export job names each part `<export name>.part<part number>`. It numbers parts consecutively in export order starting at `01`, padding each decimal number to at least two digits.

#### Part checksums

- **R3** (`export`). For each part of a split export, the export job writes exactly one checksum file named `<part name>.sha256`. The file contains the SHA-256 digest of that part's bytes.

### Justification

Bounding each part lets the SFTP server accept the order files for an export that exceeds its limit (R1, G1). The part numbers give the partner the order in which to reassemble the export (R2). A checksum for each part lets the partner verify that part independently (R3).

### Alternatives considered

- **A1. Deliver every export as a single file regardless of size.** R1 rules this out for exports above the limit. A server with the stated cap would reject the file (G1).

## Consequences

Negative:

- Partners whose loaders pick up one order file per night need to update those loaders to process all parts when R1 applies.
- Deliveries under R1 conflict with the nightly order-file count rule in example/partner-contracts ADR-0007 R3 until a replacement takes effect.

Follow-ups:

- Have the partner-relations team replace example/partner-contracts ADR-0007 R3 with a rule that provides for multipart delivery in the cases covered by R1 and one order file per night in the remaining cases.
````

### File: docs/adr/0021-one-export-file-per-run.md

````markdown
# Write one export file per partner and run unless the export is split

## Status

Proposed

### Owner

@integration-lead

### Participants and approvers

- Integration lead, @integration-lead: approves the rules.

### Related ADRs

- [example/partner-contracts ADR-0007: Deliver one file per partner and night](https://github.com/example/partner-contracts/blob/main/docs/adr/0007-one-file-per-night.md)
- [ADR-0023: Split exports larger than 2 GiB into parts with individual checksums](0023-split-exports-larger-than-2-gib.md)

## Context

Partners load the export into their own systems with a script that picks up one file per night.

## Decision

We will write all orders of a partner and run into one export file in the cases specified by R2.

### Rules

#### Export files

- **R1** (`export`). The complete export of a partner and run is named `<partner id>-<run date>.csv`.
- **R2** (`export`). Each run writes exactly one export file per partner. The split rule in ADR-0023 R1 takes precedence for exports it covers while that rule binds the change.
- **R3** (`export`). A run for a partner with no orders writes an export file with the header line only.

### Justification

The partners' load scripts expect one file (R2), and an empty file tells them the run happened (R3).
````

### Message to the user

ADR-0023 is Proposed. ADR-0021 R1 identifies the filename that serves as the base for part names, and R2 gives the split rule precedence while it binds. The reading guide gives Accepted records binding force.

- PR #140 also edits ADR-0021. Keep its proposed UTF-8 rule R4 alongside the file-count exception when reconciling the edits. [PR #140](https://github.com/example/order-export/pull/140)
- PR #152 needs an exception in ADR-0024 R1 for split exports while ADR-0023 R3 binds. The two checksum rules conflict for split exports until that exception is added. [PR #152](https://github.com/example/order-export/pull/152)
- The partner-relations team needs to replace its Accepted nightly file-count rule, ADR-0007 R3, to permit multipart delivery for oversized exports and require one order file per night in the remaining cases. Multipart delivery conflicts with R3 until its replacement takes effect. [Partner contracts ADR-0007](https://github.com/example/partner-contracts/blob/main/docs/adr/0007-one-file-per-night.md)
