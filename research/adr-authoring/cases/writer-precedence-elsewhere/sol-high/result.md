## Request 1

### File: docs/adr/0021-one-export-file-per-run.md

````markdown
# Write one export file per partner and run unless the export is split into parts

## Status

Proposed

### Owner

@integration-lead

### Participants and approvers

- Integration lead, @integration-lead: approves the rules.

### Related ADRs

- [example/partner-contracts ADR-0007: Deliver one file per partner and night](https://github.com/example/partner-contracts/blob/main/docs/adr/0007-one-file-per-night.md)
- [ADR-0023: Split exports larger than 2 GiB into parts and write a checksum for each part](0023-split-large-exports-into-parts.md)

## Context

Partners load the export into their own systems with a script that picks up one file per night.

## Decision

We will write all orders of a partner and run into one export file unless the export is split into parts.

### Terms

- **Export name**: the filename for the partner and run before any part suffix is added.

### Rules

#### Export files

- **R1** (`export`). The export name for a partner and run is `<partner id>-<run date>.csv`. The export file bears
  that name unless [ADR-0023 R2](0023-split-large-exports-into-parts.md) assigns names to the parts. This exception
  applies only while ADR-0023 R2 binds the change.
- **R2** (`export`). Each run writes exactly one export file per partner, whatever its size, unless
  [ADR-0023 R1](0023-split-large-exports-into-parts.md) requires the export to be split into parts. This exception
  applies only while ADR-0023 R1 binds the change.
- **R3** (`export`). A run for a partner with no orders writes an export file with the header line only.

### Justification

The partners' load scripts expect one file (R2), and an empty file tells them the run happened (R3).
````

### File: docs/adr/0023-split-large-exports-into-parts.md

````markdown
# Split exports larger than 2 GiB into parts and write a checksum for each part

## Status

Proposed

### Owner

@integration-lead

### Participants and approvers

- Integration lead, @integration-lead: approves the rules.

### Related ADRs

- [ADR-0021: Write one export file per partner and run unless the export is split into parts](0021-one-export-file-per-run.md)
- [ADR-0022: Upload every export file to the partner's inbound directory](0022-upload-to-the-inbound-directory.md)
- [ADR-0024: Write one checksum file per run](0024-one-checksum-file-per-run.md)
- [example/partner-contracts ADR-0007: Deliver one file per partner and night](https://github.com/example/partner-contracts/blob/main/docs/adr/0007-one-file-per-night.md)

## Context

The batch job exports each partner's orders nightly and uploads the export to the partner's SFTP server.

### Goals

- **G1**. Let partners whose SFTP servers limit file size receive the full nightly export.

### Premises

- **P1** (R1). Some partners' SFTP servers accept files up to and including 2 GiB (2147483648 bytes). A server
  with a lower limit could reject a part that meets R1.

## Decision

We will split exports larger than 2 GiB into numbered parts and write a separate checksum file for each part.

### Terms

- **Export name**: as ADR-0021 defines it.
- **Export size**: the number of bytes in the complete CSV for one partner and run, including the header.
- **Part**: an export file containing a contiguous sequence of bytes from the complete CSV for one partner and run.
- **Part name**: the filename of a part, including its part suffix.

### Rules

#### Export parts

- **R1** (`export`). When the export size exceeds 2 GiB (2147483648 bytes), the batch job writes the export
  exclusively as parts of 1 to 2147483648 bytes each. Concatenating the parts in numerical order reproduces the
  complete CSV byte for byte.
- **R2** (`export`). The batch job names the parts of each split export `<export name>.part01`,
  `<export name>.part02`, and so on in CSV byte order. It numbers the parts consecutively from 1 in decimal,
  padding the number with leading zeros to at least two digits.

#### Checksums

- **R3** (`export`). For each part of a split export, the batch job writes exactly one checksum file named
  `<part name>.sha256` containing the SHA-256 digest of that part's bytes.

### Alternatives considered

- **A1. Keep one export file per partner and run regardless of size.** R1 reverses the earlier decision in
  ADR-0021 R2 for exports above the limit. A single file one byte over the limit would exceed the server's
  capacity for one file (P1, G1).

## Consequences

Negative:

- For split exports, partners whose load scripts pick up one file per night need to change those scripts to
  read all the parts in order (R1, R2). This lets them receive the full export within the server's limit (G1).

Follow-ups:

- Ask the partner-relations team to replace the accepted rule
  [example/partner-contracts ADR-0007 R3](https://github.com/example/partner-contracts/blob/main/docs/adr/0007-one-file-per-night.md)
  in a new record that permits multiple order files for a split export and retains the one-file requirement
  for other exports.

## Open points

- **O1.** Can @integration-lead verify P1 against the affected partners' SFTP configurations or documented
  upload tests that identify the servers and show that they accept a file of exactly 2147483648 bytes?
- **O2.** Should @integration-lead approve splitting at any byte boundary or require each part to end at a
  CSV record boundary (R1)? The draft allows any byte boundary, including within a record.
- **O3.** Should @integration-lead require the batch job to upload each checksum file alongside its part or
  keep the checksum files local (R3)? The draft specifies local creation only.
````

### Message to the user

I added ADR-0023 and updated the title, Decision, ADR-0021 R1, and ADR-0021 R2. The exceptions apply only while the corresponding rules of ADR-0023 bind the change. An export of exactly 2 GiB stays in one file.

**Two conflicts need resolution.**

- PR #152 needs an exception in ADR-0024 R1 for split exports, effective only while ADR-0023 R3 binds. Until then, the proposals conflict over how many checksum files to write. The link to ADR-0024 will resolve once PR #152 merges.
- The accepted rule example/partner-contracts ADR-0007 R3 conflicts with ADR-0023 R1 until the partner-relations team replaces it with a rule that allows multiple order files for split exports. [Partner contract](https://github.com/example/partner-contracts/blob/main/docs/adr/0007-one-file-per-night.md)

PR #140 also edits ADR-0021. Its proposed UTF-8 rule, ADR-0021 R4, needs to be preserved when merging the two changes.

**ADR-0023 remains Proposed** pending three answers. Can @integration-lead verify the exact SFTP limit on the affected servers? May a part end within a CSV record, as drafted, or must it end at a record boundary? Should the job upload the checksum files alongside the parts or keep them local?

I used @integration-lead as owner and approver, following the two existing records. Is that the right assignment? Who should independently check that the ADR-0021 edits preserve the other decisions? I checked them against the supplied text.
