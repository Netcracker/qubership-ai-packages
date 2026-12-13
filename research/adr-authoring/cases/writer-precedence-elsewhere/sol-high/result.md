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

The batch job delivers nightly order exports to partners over SFTP. Some partners' SFTP servers cap each file at 2 GiB
(2147483648 bytes).

## Decision

We will split exports larger than 2 GiB and write a checksum file for each part.

### Terms

- **Export name**: the name assigned by the naming rule in ADR-0021 R1, including the file extension.
- **Export size**: the size in bytes of the complete CSV export before splitting.

### Rules

#### Export parts

- **R1** (`export`). When a partner's export size exceeds 2 GiB (2147483648 bytes), the batch job writes the export only
  as two or more parts, each at most 2 GiB.
- **R2** (`export`). For a split export, the batch job names the parts `<export name>.part01`, `<export name>.part02`,
  and so on. Part numbers increase by one in export order and use at least two digits.

#### Checksums

- **R3** (`export`). For each part of a split export, the batch job writes exactly one checksum file named
  `<part name>.sha256` containing the SHA-256 digest of that part's bytes.

### Justification

The parts fit within the affected SFTP servers' per-file limit (R1). The part numbers identify the order of the export
contents (R2). A separate checksum lets a partner verify each part independently (R3).

### Alternatives considered

- **A1. Keep the single-file export of ADR-0021 R2 for oversized exports.** R1 rejects this option because an export
  above the server's file limit cannot be delivered as one file.

## Consequences

Negative:

- Partners whose load scripts pick up one order file per night need to adapt those scripts to process a split export
  (R1, R2).

Follow-ups:

- Coordinate with the partner-relations team on a replacement for the nightly order-file count rule in
  example/partner-contracts ADR-0007 R3. The replacement needs to allow multipart delivery for exports covered by R1
  and preserve single-file delivery in the other cases.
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

We will write all orders of a partner and run into one export file, subject to the exception in R2.

### Rules

#### Export files

- **R1** (`export`). The export name of a partner and run is `<partner id>-<run date>.csv`. The batch job uses the
  export name as the filename. For split exports, this filename requirement gives way to the part naming rule in
  ADR-0023 R2 while that rule binds the change.
- **R2** (`export`). Each run writes exactly one export file per partner, whatever its size. This requirement gives
  way for exports covered by the splitting rule in ADR-0023 R1 while that rule binds the change.
- **R3** (`export`). A run for a partner with no orders writes an export file with the header line only.

### Justification

The partners' load scripts expect one file (R2), and an empty file tells them the run happened (R3).
````

### Message to the user

ADR-0023 is `Proposed`, with `@integration-lead` as owner and approver. Under the reading guide, only `Accepted` records bind a change.

- ADR-0021 R1 and R2 now give way to the part naming and splitting rules, respectively, while those rules bind the change. The title and decision reflect the exception. PR #140 also edits ADR-0021, so carry its UTF-8 rule forward when integrating both changes. [PR #140](https://github.com/example/order-export/pull/140)
- ADR-0024 R1 in PR #152 contradicts ADR-0023 R3 for split exports until it gets an exception. Its one-checksum-file rule needs to give way for exports covered by ADR-0023 R3 while that rule binds the change. [PR #152](https://github.com/example/order-export/pull/152)
- The accepted `example/partner-contracts` ADR-0007 R3 contradicts ADR-0023 R1 for oversized exports until the partner-relations team replaces R3. The replacement needs to permit multipart delivery for those exports and preserve single-file delivery for the remaining cases. [Partner contracts ADR-0007](https://github.com/example/partner-contracts/blob/main/docs/adr/0007-one-file-per-night.md)
