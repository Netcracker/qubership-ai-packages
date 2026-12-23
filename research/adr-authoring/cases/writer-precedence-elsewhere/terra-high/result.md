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
- [ADR-0023: Split exports larger than 2 GiB into parts](0023-split-large-exports-into-parts.md)

## Context

Partners load the export into their own systems with a script that picks up one file per night.

## Decision

We will write all orders of a partner and run into one export file, except for large exports covered by ADR-0023 R1.

### Rules

#### Export files

- **R1** (`export`). The export file of a partner and run is named `<partner id>-<run date>.csv`. While ADR-0023 R2
  binds the change, its naming rule applies to parts of a large export instead.
- **R2** (`export`). Each run writes exactly one export file per partner, whatever its size. While ADR-0023 R1 binds
  the change, its splitting rule applies to a large export instead.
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

TBD

### Participants and approvers

- TBD: approves the rules.

### Related ADRs

- [ADR-0021: Write one export file per partner and run, except for large exports](0021-one-export-file-per-run.md)
- [example/partner-contracts ADR-0007: Deliver one file per partner and night](https://github.com/example/partner-contracts/blob/main/docs/adr/0007-one-file-per-night.md)

## Context

The job exports each partner's orders nightly and uploads the export to the partner's SFTP server. Some partners'
servers cap a file at 2 GiB (2147483648 bytes).

### Goals

- **G1**. Let partners whose SFTP servers cap a file at 2 GiB receive larger exports.

## Decision

We will split exports larger than 2 GiB into parts and give each part its own checksum file.

### Terms

- **Export name**: the name the export would have under ADR-0021 R1.
- **Large export**: a partner's export for a run whose complete content exceeds 2 GiB (2147483648 bytes).

### Rules

#### Export parts

- **R1** (`export`). For a large export, the job writes the export content as multiple parts, each at most 2 GiB
  (2147483648 bytes). Concatenating the parts in numeric order reproduces the complete export content.
- **R2** (`export`). For a large export, the job names each part `<export name>.part<N>`, where `<N>` is its
  consecutive decimal sequence number, starting at `01` and padded to at least two digits.
- **R3** (`export`). For each part of a large export, the job writes a checksum file named `<part name>.sha256`
  containing the SHA-256 checksum of that part.

### Justification

The size limit lets partners with capped SFTP servers receive a large export (R1, G1). Numbered names identify the
order in which to reconstruct it (R2). A checksum for each part lets a recipient check each part separately (R3).

### Alternatives considered

- **A1. Write one export file regardless of size.** A file larger than 2 GiB exceeds the stated server cap (R1, G1).

## Consequences

Negative:

- Partners that pick up one file per night may need to change their load scripts to process large exports. The parts
  let the job deliver those exports to servers with the stated cap (R1, G1).

Follow-ups:

- Ask the partner-relations team to replace the one-order-file rule of example/partner-contracts ADR-0007 R3 with
  rules that cover both large exports and the remaining cases.

## Open points

- **O1.** Should parts be consecutive byte ranges that reconstruct the export by concatenation, as R1 assumes, or
  independently readable CSV files? The integration and partner-relations teams decide; the answer affects R1.
- **O2.** Should numbering continue beyond `99` with at least two digits, as R2 assumes, or should the number of
  parts be limited? The integration and partner-relations teams decide; the answer affects R2.
````

### Message to the user

ADR-0023 proposes splitting large exports. I also updated ADR-0021 R1 and R2 so their exceptions apply while the corresponding ADR-0023 rules bind. PR #140 also edits ADR-0021; reconcile its UTF-8 rule when the branches merge.

Two rules outside this branch conflict with the proposal:

- Accepted example/partner-contracts ADR-0007 R3 conflicts with ADR-0023 R1 for large exports. The partner-relations team needs to replace R3 with rules covering both large exports and the remaining cases. Until then, the rules contradict each other.
- Proposed ADR-0024 R1 in PR #152 conflicts with ADR-0023 R3 for large exports. It needs an exception for ADR-0023 R3 while that rule binds. Until then, the rules contradict each other.

Who should own ADR-0023, and who should approve its rules? Should parts be consecutive byte ranges or independently readable CSV files? Should numbering continue beyond `99`, or should the number of parts be limited?
