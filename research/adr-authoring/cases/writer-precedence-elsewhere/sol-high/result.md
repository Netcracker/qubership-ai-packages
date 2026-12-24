## Request 1

### File: docs/adr/0021-one-export-file-per-run.md

````markdown
# Write one export file per partner and run unless the export requires splitting

## Status

Proposed

### Owner

@integration-lead

### Participants and approvers

- Integration lead, @integration-lead: approves the rules.

### Related ADRs

- [example/partner-contracts ADR-0007: Deliver one file per partner and night](https://github.com/example/partner-contracts/blob/main/docs/adr/0007-one-file-per-night.md)
- [ADR-0023: Split exports larger than 2 GiB and write a checksum file for each part](0023-split-exports-larger-than-2-gib.md)

## Context

Partners load the export into their own systems with a script that picks up one file per night.

## Decision

We will write all orders of a partner and run into one export file unless the export requires splitting.

### Rules

#### Export files

- **R1** (`export`). The export file of a partner and run is named `<partner id>-<run date>.csv`.
  For a split export, this name serves as the export name for ADR-0023 R3, which governs the names of the parts.
  This exception holds only while ADR-0023 R3 binds the change.
- **R2** (`export`). Each run writes exactly one export file per partner.
  The exception is an export that ADR-0023 R1 requires the run to split.
  This exception holds only while ADR-0023 R1 binds the change.
- **R3** (`export`). A run for a partner with no orders writes an export file with the header line only.

### Justification

The partners' load scripts expect one file (R2), and an empty file tells them the run happened (R3).
````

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

- [ADR-0021: Write one export file per partner and run unless the export requires splitting](0021-one-export-file-per-run.md)
- [ADR-0022: Upload every export file to the partner's inbound directory](0022-upload-to-the-inbound-directory.md)
- [ADR-0024: Write one checksum file per run](0024-one-checksum-file-per-run.md)
- [example/partner-contracts ADR-0007: Deliver one file per partner and night](https://github.com/example/partner-contracts/blob/main/docs/adr/0007-one-file-per-night.md)

## Context

The batch job exports each partner's orders nightly and uploads the export to the partner's SFTP server.

### Goals

- **G1**. Let partners whose SFTP servers limit individual files to 2 GiB receive the full nightly export.

### Premises

- **P1** (R1, R2). The affected partners' SFTP servers accept files up to and including 2 GiB (2147483648 bytes)
  and reject larger files. A lower limit could prevent delivery of a part or an unsplit export. A higher limit
  could make splitting unnecessary for some exports.

## Decision

We will split each export larger than 2 GiB into parts of at most 2 GiB and write a SHA-256 checksum file for
each part.

### Terms

- **Export size**. The number of bytes in the complete export before splitting, including the header line.
- **Export name**. The filename that ADR-0021 R1 assigns to the export before splitting.
- **Part**. An export file that contains a contiguous sequence of bytes from a split export.
- **Part name**. The full filename of a part, including its part number.

### Rules

#### Export parts

- **R1** (`export`). When a partner's export size exceeds 2 GiB (2147483648 bytes), the run writes the export
  only as two or more nonempty parts. Concatenating the parts in part number order reproduces the complete
  export byte for byte.
- **R2** (`export`). Each part of a split export contains at most 2 GiB (2147483648 bytes).
- **R3** (`export`). The run names the parts of each split export `<export name>.part01`, `<export name>.part02`,
  and so on in the order of their bytes in the export. Part numbers increase by one and use decimal digits
  with a minimum width of two, so `.part100` follows `.part99`.

#### Checksums

- **R4** (`export`). The run writes exactly one checksum file for each part of a split export.
- **R5** (`export`). The run names each part's checksum file `<part name>.sha256`.
- **R6** (`export`). Each part's checksum file contains the SHA-256 digest of the bytes of that part.

### Justification

A separate checksum lets a partner verify a part before joining it to the rest of the export (R4, R5, R6).

### Alternatives considered

- **A1. Write one export file per partner and run regardless of size.** R1 reverses the earlier decision in
  ADR-0021 R2 for exports above the limit. A single file even one byte over the limit would fail to upload
  to a server described by P1 (G1).

## Consequences

Negative:

- Partners whose load scripts pick up one file per night need to change those scripts to collect and join
  the parts of a split export (R1, R3). This lets them receive exports that exceed their server's limit (G1).

Follow-ups:

- Ask the partner-relations team to supersede example/partner-contracts ADR-0007 R3 with a rule that permits
  multiple order files for a split export and retains one order file for an unsplit export.

## Open points

- **O1.** The integration lead, @integration-lead, verifies P1 against the affected partners' SFTP configurations.
  Which server documentation or recorded upload results identify each environment and confirm that it accepts
  2147483648 bytes and rejects 2147483649 bytes?
- **O2.** The integration lead, @integration-lead, decides where a part may end (R1, R2). R1 assumes a split
  can fall anywhere between bytes, including within a UTF-8 character or CSV record. Should splits instead
  preserve complete UTF-8 characters or complete CSV records?
- **O3.** The integration lead, @integration-lead, decides whether the job uploads each checksum file alongside
  its part or keeps the checksum files local (R4, R5, R6).
````

### Message to the user

I added proposed ADR-0023 and updated the title, decision, ADR-0021 R1, and ADR-0021 R2. The exceptions apply only while the corresponding rules of ADR-0023 bind the change. An export of exactly 2 GiB stays in one file.

- **PR #152** needs an exception in ADR-0024 R1 for split exports while ADR-0023 R4 binds the change. Until then, the proposed checksum counts conflict. The relative link to ADR-0024 will resolve once PR #152 merges.
- **PR #140** also edits ADR-0021. Its proposed ADR-0021 R4 needs clarification on whether UTF-8 applies to the complete export or to each part. A split within a character would conflict with the latter reading.
- **Partner contracts** still require one order file per night. The partner-relations team needs to supersede example/partner-contracts ADR-0007 R3 to permit multiple files for split exports. The rules conflict until that replacement takes effect.

Three questions block acceptance. Which server documentation or upload results verify the 2 GiB limit for each affected partner? May a split fall anywhere between bytes, or must it preserve complete UTF-8 characters or CSV records? Should the job upload each checksum file alongside its part or keep it local?
