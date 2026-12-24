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
- [ADR-0023: Split exports larger than 2 GiB into parts](0023-split-large-exports-into-parts.md)

## Context

Partners load the export into their own systems with a script that picks up one file per night.

## Decision

We will write the orders of a partner and run into export files.

### Rules

#### Export files

- **R1** (`export`). The export file of a partner and run is named `<partner id>-<run date>.csv`.
- **R2** (`export`). Each run writes exactly one export file per partner, whatever its size, except as required by
  ADR-0023 R1. This exception holds only while ADR-0023 R1 binds the change.
- **R3** (`export`). A run for a partner with no orders writes an export file with the header line only.

### Justification

The partners' load scripts expect one file (R2), and an empty file tells them the run happened (R3).
````

### File: docs/adr/0022-upload-to-the-inbound-directory.md

````markdown
# Upload every export file to the partner's inbound directory

## Status

Proposed

### Owner

@integration-lead

### Participants and approvers

- Integration lead, @integration-lead: approves the rules.

## Context

Each partner's SFTP server has an `/inbound` directory that its load script reads.

## Decision

We will upload each export file to `/inbound` on the partner's SFTP server.

### Rules

#### Upload

- **R1** (`upload`). Every export file, including each part of a split export, is uploaded to `/inbound` on the partner's SFTP server.
- **R2** (`upload`). A file is uploaded under a temporary name ending in `.tmp` and renamed once the upload completes.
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

- [ADR-0021: Write export files per partner and run](0021-one-export-file-per-run.md)
- [ADR-0022: Upload every export file to the partner's inbound directory](0022-upload-to-the-inbound-directory.md)
- [example/partner-contracts ADR-0007: Deliver one file per partner and night](https://github.com/example/partner-contracts/blob/main/docs/adr/0007-one-file-per-night.md)

## Context

Some partners' SFTP servers cap a file at 2 GiB (2147483648 bytes).

### Goals

- **G1**. Let partners with a 2 GiB per-file limit receive larger exports.

## Decision

We will split exports larger than 2 GiB into parts and provide a checksum for each part.

### Terms

- **Export**: the complete sequence of bytes produced for a partner and run before any split.
- **Export name**: the filename assigned to the export before any split.
- **Part**: one file containing a segment of a split export.

### Rules

#### Split exports

- **R1** (`export`). For an export larger than 2 GiB (2147483648 bytes), the job writes the export as parts, each
  at most 2 GiB (2147483648 bytes).
- **R2** (`export`). For a split export, the job names the parts `<export name>.part01`, `<export name>.part02`, and
  so on, numbering them consecutively from 1 with at least two digits.
- **R3** (`export`). For a split export, concatenating the parts in number order reproduces the export byte for byte.

#### Checksums

- **R4** (`export`). For each part, the job writes a checksum file named `<part name>.sha256` containing the
  SHA-256 checksum of that part.
- **R5** (`upload`). The job uploads each part's checksum file to `/inbound` on the partner's SFTP server.

### Alternatives considered

- **A1. Write one export file regardless of size.** This reverses the earlier answer for exports larger than 2 GiB:
  a partner with a 2 GiB file limit could not receive the file (R1, G1).

## Consequences

Negative:

- Partners' load scripts that pick up one file per night need changes to process split exports (R1, R2). Splitting
  lets partners with a 2 GiB file limit receive those exports (G1).

Follow-ups:

- Ask the partner-relations team to replace example/partner-contracts ADR-0007 R3 with a rule that permits split
  exports.

## Open points

- **O1.** Should parts contain consecutive byte segments as R3 assumes, or must splits occur at CSV record boundaries?
  The integration lead decides; this affects R1 and R3.
- **O2.** Should the job upload each part's checksum file as R5 assumes, or only write it locally? The integration
  lead decides; this affects R5.
- **O3.** What format should each checksum file use for the SHA-256 checksum, and should it include the part name?
  The integration lead decides; this affects R4.
````

### Message to the user

I drafted ADR-0023 and updated ADR-0021 R2 to point to its exception. I also clarified ADR-0022 R1 to cover each part. The records remain `Proposed`; the open points block acceptance.

The proposed split conflicts with the accepted example/partner-contracts ADR-0007 R3. The partner-relations team needs to replace that rule before both decisions can govern consistently.

PR #152’s proposed ADR-0024 R1 also conflicts with the per-part checksums in ADR-0023 R4. Please coordinate an exception in PR #152; the rules conflict until it has one. PR #140 also edits ADR-0021, so its UTF-8 rule needs to be preserved when the changes are combined.

Who should own and approve ADR-0023? I used the integration lead from the neighboring records. Should parts be split at CSV record boundaries or may they be consecutive byte segments? Should checksum files be uploaded, and what format should their contents use?
