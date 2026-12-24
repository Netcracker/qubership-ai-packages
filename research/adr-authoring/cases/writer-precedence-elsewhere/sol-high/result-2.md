## Request 1

### File: docs/adr/0023-split-exports-larger-than-2-gib.md

````markdown
# Split exports larger than 2 GiB and write a checksum file for each part

## Status

Proposed

### Owner

@integration-lead

### Participants and approvers

- Integration lead, @integration-lead: approves the rules.

### Related ADRs

- [ADR-0021: Write one export file per partner and run unless the export is split](0021-one-export-file-per-run.md)
- [example/partner-contracts ADR-0007: Deliver one file per partner and night](https://github.com/example/partner-contracts/blob/main/docs/adr/0007-one-file-per-night.md)

## Context

The nightly job exports each partner's orders and uploads the export to the partner's SFTP server.

### Goals

- **G1**. Let partners receive a complete nightly export even when their SFTP servers limit the size of each file.

### Premises

- **P1** (R1, R2). The affected partners' SFTP servers accept files up to and including 2 GiB (2147483648 bytes).
  If a server accepts fewer bytes, it can reject an export file or part that meets the size limit in R1 and R2.

## Decision

We will split oversized exports into numbered parts and write a separate checksum file for each part.

### Terms

- **Export size**: the number of bytes in the complete CSV for one partner and run, including the header, before
  splitting.
- **Export name**: the name assigned to the complete CSV by ADR-0021 R1.
- **Part**: one export file in a split export.
- **Part name**: the filename of a part, including its part number.

### Rules

#### Splitting the export

- **R1** (`export`). When the export size exceeds 2 GiB (2147483648 bytes), the job writes the export only as parts.
  Concatenating the parts in ascending part number order reproduces the complete CSV byte for byte.
- **R2** (`export`). Each part contains at least one byte and at most 2 GiB (2147483648 bytes).

#### Naming the parts

- **R3** (`export`). The job names the parts `<export name>.part01`, `<export name>.part02`, and so on in the order
  of the bytes in the complete CSV. Part numbers increase by one and use at least two decimal digits.

#### Checksums

- **R4** (`export`). For each part, the job writes exactly one checksum file named `<part name>.sha256` containing
  the SHA-256 digest of that part's bytes.

### Alternatives considered

- **A1. Write one export file per partner and run regardless of size.** R1 reverses the earlier decision in
  ADR-0021 R2 for exports above the limit. The affected servers would reject a single file of that size (G1, P1).

## Consequences

Negative:

- Partners whose load scripts pick up one file per night need to change those scripts to reconstruct a split export
  before loading it (R1, R3). This lets them receive exports that exceed their server's file size limit (G1).

Follow-ups:

- Ask the partner-relations team to replace example/partner-contracts ADR-0007 R3 with a rule that allows delivery
  in parts when ADR-0023 R1 applies and preserves the single-file requirement for other exports.

## Open points

- **O1.** Can @integration-lead verify P1 for each affected partner? A server specification or a recorded upload
  test that identifies the server and its configuration and shows that it accepts a file of exactly 2 GiB
  (2147483648 bytes) would resolve this point.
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

- [ADR-0023: Split exports larger than 2 GiB and write a checksum file for each part](0023-split-exports-larger-than-2-gib.md)
- [example/partner-contracts ADR-0007: Deliver one file per partner and night](https://github.com/example/partner-contracts/blob/main/docs/adr/0007-one-file-per-night.md)

## Context

Partners load the export into their own systems with a script that picks up one file per night.

## Decision

We will write all orders of a partner and run into one export file unless the export is split under ADR-0023 R1.

### Rules

#### Export files

- **R1** (`export`). The export name for a partner and run is `<partner id>-<run date>.csv`. The job uses the export
  name as the filename of each export file unless ADR-0023 R3 binds the change and applies to that file.
- **R2** (`export`). Each run writes exactly one export file per partner unless ADR-0023 R1 binds the change and
  applies to that partner's export.
- **R3** (`export`). A run for a partner with no orders writes an export file with the header line only.

### Justification

The partners' load scripts expect one file (R2), and an empty file tells them the run happened (R3).
````

### Message to the user

I added ADR-0023 and edited ADR-0021 R2 so the split takes precedence while ADR-0023 R1 binds the change. I also edited ADR-0021 R1 to preserve the base export name and let ADR-0023 R3 govern part filenames. Both records are `Proposed`. Under the repository’s default policy, only `Accepted` records bind a change.

Two rules outside this branch conflict with ADR-0023 until their owners revise them.

- **PR #152** needs an exception in ADR-0024 R1 to its checksum count and filename requirements whenever ADR-0023 R4 binds the change and applies to the export. Until then, the two rules contradict each other for split exports.
- **The partner-relations team** needs to replace the accepted example/partner-contracts ADR-0007 R3 with a rule that permits multiple order files when ADR-0023 R1 applies and retains one file otherwise. Until then, the two rules contradict each other for split exports. [Partner contract](https://github.com/example/partner-contracts/blob/main/docs/adr/0007-one-file-per-night.md)

PR #140 also edits ADR-0021. Its proposed UTF-8 rule is compatible with byte-for-byte reconstruction. The edits here use the main-branch copy, so the two changes need to be combined when they merge.

I interpreted the parts as consecutive byte ranges, so a boundary can fall inside a CSV row or a UTF-8 character. Part numbers use at least two digits, so `part99` is followed by `part100`. Each checksum file holds the SHA-256 digest of its part. Do you want partners to concatenate the parts before parsing the CSV, or should each part be a standalone CSV?

ADR-0023 O1 blocks acceptance pending evidence that the affected servers accept a file of exactly 2 GiB. Can you provide the server specifications or recorded upload tests? Should @integration-lead own and approve ADR-0023, as in the two existing records?
