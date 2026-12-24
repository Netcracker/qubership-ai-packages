## Request 1

### File: docs/adr/0021-one-export-file-per-run.md

````markdown
# Write export files per partner and run

## Status

Proposed

### Owner

@integration-lead

### Participants and approvers

- Integration lead, @integration-lead: approves the rules.

### Related ADRs

- [example/partner-contracts ADR-0007: Deliver one file per partner and night](https://github.com/example/partner-contracts/blob/main/docs/adr/0007-one-file-per-night.md)
- [ADR-0023: Split exports larger than 2 GiB into parts](0023-split-exports-larger-than-2-gib.md)

## Context

Partners load the export into their own systems with a script that picks up one file per night.

## Decision

We will write all orders of a partner and run into export files.

### Rules

#### Export files

- **R1** (`export`). The export file of a partner and run is named `<partner id>-<run date>.csv`. While
  ADR-0023 R2 binds the change, ADR-0023 R2 takes precedence for the names of parts.
- **R2** (`export`). Each run writes exactly one export file per partner, whatever its size. While
  ADR-0023 R1 binds the change, ADR-0023 R1 takes precedence for an export larger than 2 GiB.
- **R3** (`export`). A run for a partner with no orders writes an export file with the header line only.

### Justification

The partners' load scripts expect one file (R2), and an empty file tells them the run happened (R3).
````

### File: docs/adr/0023-split-exports-larger-than-2-gib.md

````markdown
# Split exports larger than 2 GiB into parts

## Status

Proposed

### Owner

<owner>

### Participants and approvers

- <Participants and approvers>

### Related ADRs

- [ADR-0021: Write export files per partner and run](0021-one-export-file-per-run.md)
- [example/partner-contracts ADR-0007: Deliver one file per partner and night](https://github.com/example/partner-contracts/blob/main/docs/adr/0007-one-file-per-night.md)

## Context

Some partners' SFTP servers cap a file at 2 GiB (2147483648 bytes). Partner load scripts pick up one file per night.

### Goals

- **G1**. Let partners with a 2 GiB file limit receive larger exports.

### Premises

- **P1** (R1). The relevant partners' SFTP servers accept files of up to 2 GiB (2147483648 bytes). If a server has a
  lower limit, R1 can produce a part that the server rejects. The environments and evidence for this limit need
  verification.

## Decision

We will split an export larger than 2 GiB into parts and write a checksum file for each part.

### Terms

- **Export**: the ordered bytes of the CSV for one partner and run before splitting.
- **Export name**: the name the export would have as a single file.

### Rules

#### Parts

- **R1** (`export`). For an export larger than 2 GiB (2147483648 bytes), the job writes parts of at most 2 GiB each.
  Concatenating the parts in order produces the export.
- **R2** (`export`). For an export larger than 2 GiB, the job names its parts `<export name>.part01`,
  `<export name>.part02`, and so on, using consecutive decimal numbers starting at 1 and at least two digits per number.

#### Checksums

- **R3** (`export`). For each part of an export larger than 2 GiB, the job writes a file named
  `<part name>.sha256` containing the SHA-256 checksum of that part.

### Alternatives considered

- **A1. Write one export file regardless of size.** This reverses the earlier answer in ADR-0021 R2 for exports larger
  than 2 GiB. Such a file can exceed a partner's SFTP limit (G1); R1 requires parts for that case.

## Consequences

Negative:

- Partners receiving a split export need a way to process multiple parts (R1, R2). This lets the job keep each part
  within the stated SFTP file limit (G1).

Follow-ups:

- Ask the partner-relations team to replace example/partner-contracts ADR-0007 R3 with a rule that accommodates
  ADR-0023 R1 for split exports.

## Open points

- **O1.** Who verifies P1 for the affected partner servers, and what server documentation or observations identify the
  environments and establish their file limits?
- **O2.** Should parts be byte ranges that reconstruct the export by concatenation, or must each part also be an
  independently valid CSV with its own header and complete rows? The integration lead decides; this affects R1.
- **O3.** Should numbering continue with `.part100` after `.part99`, as R2 assumes, or use another convention? The
  integration lead decides; this affects R2.
- **O4.** What representation should the checksum file contain, such as a hexadecimal digest alone or a digest and
  filename? The integration lead decides; this affects R3.
````

### Message to the user

The draft updates ADR-0021 R1 and ADR-0021 R2 with conditional exceptions for ADR-0023 R2 and ADR-0023 R1, respectively. It also adjusts ADR-0021’s title and Decision to accommodate parts. PR #140 also edits ADR-0021, so its UTF-8 rule will need to be preserved when the changes are combined.

example/partner-contracts ADR-0007 R3 contradicts ADR-0023 R1 for split exports. The partner-relations team needs to replace that accepted rule with one that accommodates split exports; the conflict remains until it does.

PR #152’s proposed ADR-0024 R1 also conflicts with ADR-0023 R3 for split exports. Add a conditional exception to ADR-0024 R1 giving ADR-0023 R3 precedence while it binds. The proposals contradict each other until that exception is made.

Who owns and approves ADR-0023? Who can verify the affected SFTP server limits? For split exports, should parts reconstruct the original byte-for-byte, or should each be an independently valid CSV? Should numbering continue with `.part100` after `.part99`? What format should each checksum file use?
