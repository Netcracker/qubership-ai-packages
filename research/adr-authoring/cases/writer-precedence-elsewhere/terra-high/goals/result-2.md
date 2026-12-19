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

- [ADR-0023: Split exports larger than 2 GiB into parts](0023-split-large-exports-into-parts.md)
- [example/partner-contracts ADR-0007: Deliver one file per partner and night](https://github.com/example/partner-contracts/blob/main/docs/adr/0007-one-file-per-night.md)

## Context

Partners load the export into their own systems with a script that picks up one file per night.

## Decision

We will write all orders of a partner and run into one export file, except when ADR-0023 R1 applies.

### Rules

#### Export files

- **R1** (`export`). The export file of a partner and run is named `<partner id>-<run date>.csv`. While ADR-0023 R2
  binds the change, that rule governs the names of parts of an export larger than 2 GiB.
- **R2** (`export`). Each run writes exactly one export file per partner, whatever its size. While ADR-0023 R1 binds
  the change, that rule governs exports larger than 2 GiB.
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

<owner>

### Participants and approvers

- <approver>: approves the rules.

### Related ADRs

- [ADR-0021: Write one export file per partner and run, except for large exports](0021-one-export-file-per-run.md)
- [example/partner-contracts ADR-0007: Deliver one file per partner and night](https://github.com/example/partner-contracts/blob/main/docs/adr/0007-one-file-per-night.md)

## Context

Some partners' SFTP servers cap a file at 2 GiB (2147483648 bytes). Partners use scripts to load their nightly
exports. The delivery count is also governed by example/partner-contracts ADR-0007 R3.

## Decision

We will split exports larger than 2 GiB into parts and write a checksum file for each part.

### Terms

- **Export name**: the name the export would have as a single file under ADR-0021 R1.
- **Part**: one of the files that together contain an export larger than 2 GiB.

### Rules

#### Export parts

- **R1** (`export`). For an export larger than 2 GiB (2147483648 bytes), the job writes the export as parts of at
  most 2 GiB each. Concatenating the parts in order reproduces the export byte for byte.
- **R2** (`export`). For an export larger than 2 GiB, the job names its parts `<export name>.part01`,
  `<export name>.part02`, and so on, using consecutive decimal numbers in order, padded to at least two digits.

#### Checksums

- **R3** (`export`). For each part of an export larger than 2 GiB, the job writes a checksum file named
  `<part name>.sha256` containing the SHA-256 checksum of that part.

### Justification

Splitting large exports limits the size of each part to the cap used by some partners' SFTP servers (R1). Ordered
names identify the parts for reconstruction (R2). A checksum for each part lets a partner verify each file
independently (R3).

### Alternatives considered

- **A1. Write a single export file regardless of size.** A file larger than 2 GiB exceeds the cap used by some
  partners' SFTP servers (R1).

## Consequences

Negative:

- Partners that receive parts need a way to process or reconstruct the export. Their existing load scripts pick up
  one file per night.
- A partner may need to verify multiple checksum files for one export (R3).

Follow-ups:

- Ask the partner-relations team to replace example/partner-contracts ADR-0007 R3 with a rule that covers both
  single-file deliveries and deliveries split under ADR-0023 R1.

## Open points

- **O1.** Should parts be consecutive byte ranges, as R1 assumes, or must each part be an independently readable CSV
  file with its own header? The integration lead and partner-relations team decide; this affects R1.
- **O2.** Should part numbers continue with as many digits as needed after `part99`, as R2 assumes, or is there a
  maximum number of parts? The integration lead decides; this affects R2.
- **O3.** What format should the checksum file contain: a hexadecimal digest alone, or a digest and filename in a
  specified checksum-tool format? The integration lead and partner-relations team decide; this affects R3.
````

### Message to the user

ADR-0023 is proposed. I added conditional exceptions to ADR-0021 R1 and R2 and updated its title and Decision sentence. PR #140 also edits ADR-0021, so these changes will need to be reconciled with its UTF-8 rule.

The proposed split conflicts with the accepted example/partner-contracts ADR-0007 R3. The partner-relations team needs to replace that rule with one covering both single-file and split deliveries; the rules contradict each other until then.

PR #152’s proposed ADR-0024 R1 also conflicts with ADR-0023 R3 for split exports. If PR #152 proceeds, ADR-0024 R1 needs an exception pointing to ADR-0023 R3 that applies while ADR-0023 R3 binds. The two rules contradict each other for split exports until that exception is added.

Who owns ADR-0023, and who approves its rules? The record also asks the integration lead and partner-relations team to resolve the part format, numbering, and checksum format in its open points.
