## Request 1

### File: docs/adr/0023-split-large-exports.md

````markdown
# Split large exports and write a checksum file for each part

## Status

Proposed

### Owner

@integration-lead

### Participants and approvers

- @integration-lead, the integration lead, approves the rules.

### Related ADRs

- [ADR-0021: Write one export file per partner and run by default](0021-one-export-file-per-run.md)
- [example/partner-contracts ADR-0007: Deliver one file per partner and night](https://github.com/example/partner-contracts/blob/main/docs/adr/0007-one-file-per-night.md)

## Context

The batch job exports each partner's orders every night. Some partners' SFTP servers accept files up to 2 GiB
(2147483648 bytes) per file.

## Decision

We will split exports that exceed the SFTP file size limit into numbered parts and write a separate checksum
file for each part.

### Terms

- The **export name** is the name that ADR-0021 R1 specifies for the partner and run.
- An **export part** is an export file containing a contiguous segment of the CSV bytes for one partner and run.

### Rules

#### Export parts

- **R1** (`export`). The batch job writes an export larger than 2 GiB (2147483648 bytes) only as two or more
  export parts. Each part is at most 2 GiB (2147483648 bytes). Concatenating the parts in part number order
  reproduces the full export byte for byte.
- **R2** (`export`). The batch job names each export part `<export name>.part<part number>`. Part numbers
  start at 1 and increase by one in the order of the CSV bytes. The batch job writes the number in decimal
  with at least two digits, as in `<export name>.part01` and `<export name>.part02`.

#### Checksum files

- **R3** (`export`). The batch job writes exactly one checksum file for each export part. The file is named
  `<part name>.sha256` and contains the SHA-256 digest of that part's bytes.

### Justification

The size limit lets the batch job send large exports to partners whose SFTP servers cap individual files at
2 GiB (R1). The filenames give partners the order in which to reassemble an export (R2). A digest for each
part lets partners verify a part independently (R3).

### Alternatives considered

- **A1. Write one export file regardless of size.** R1 rejects this design because a server with the stated
  cap cannot accept a larger file.

## Consequences

**Negative**

- A partner whose load script picks up one file per night needs to update it to load all the parts of a
  split export (R1).

**Follow-ups**

- Ask the partner-relations team to replace the order-file count rule in example/partner-contracts ADR-0007 R3.
  The replacement should permit the export parts that R1 specifies while R1 binds the change and preserve the
  existing count for other deliveries.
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
- [ADR-0023: Split large exports and write a checksum file for each part](0023-split-large-exports.md)

## Context

Partners load the export into their own systems with a script that picks up one file per night.

## Decision

By default, we will write all orders of a partner and run into one export file.

### Rules

#### Export files

- **R1** (`export`). The export name for a partner and run is `<partner id>-<run date>.csv`. Each export file
  uses that name, except for export parts covered by ADR-0023 R2 while that rule binds the change.
- **R2** (`export`). Each run writes exactly one export file per partner, except for exports covered by
  ADR-0023 R1 while that rule binds the change.
- **R3** (`export`). A run for a partner with no orders writes an export file with the header line only.

### Justification

The partners' load scripts expect one file (R2), and an empty file tells them the run happened (R3).
````

### Message to the user

ADR-0023 is Proposed. ADR-0021 R1 and R2 now have exceptions for part filenames and split exports, respectively. Each exception applies only while the corresponding ADR-0023 rule binds the change. The reading guide makes Accepted records binding.

- The accepted `example/partner-contracts` ADR-0007 R3 conflicts with ADR-0023 R1 for split exports until the partner-relations team replaces it. The replacement needs to permit multiple order files for the exports covered by ADR-0023 R1 while it binds and require one order file per partner per night for other deliveries.
- PR #152’s proposed ADR-0024 R1 conflicts with ADR-0023 R3 for split exports until it gains an exception. Its one-checksum rule needs to yield for the split exports covered by ADR-0023 R3 while that rule binds the change.
- PR #140 also edits ADR-0021. Carry its UTF-8 rule, R4, forward when reconciling the edits. The part size limit allows splits at UTF-8 character boundaries.
