## Request 1

### File: docs/adr/0021-one-export-file-per-run.md

````markdown
# Write one export file per partner and run unless the export must be split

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

We will write all orders of a partner and run into one export file unless the export must be split.

### Rules

#### Export files

- **R1** (`export`). The export name for a partner and run is `<partner id>-<run date>.csv`. The job uses the export
  name as the filename of the single export file unless ADR-0023 R3 applies to the parts of a split export.
  This exception holds only while ADR-0023 R3 binds the change.
- **R2** (`export`). Each run writes exactly one export file per partner unless ADR-0023 R1 requires the job to split
  the export. This exception holds only while ADR-0023 R1 binds the change.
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

- [ADR-0021: Write one export file per partner and run unless the export must be split](0021-one-export-file-per-run.md)
- [ADR-0022: Upload every export file to the partner's inbound directory](0022-upload-to-the-inbound-directory.md)
- [example/partner-contracts ADR-0007: Deliver one file per partner and night](https://github.com/example/partner-contracts/blob/main/docs/adr/0007-one-file-per-night.md)

## Context

The nightly job uploads each partner's orders to the partner's SFTP server. Partners use load scripts that pick up
one file per night.

### Goals

- **G1**. Let partners receive a complete nightly export even when their SFTP servers limit the size of each file.

### Premises

- **P1** (R1, R2). Some partners' SFTP servers accept files up to and including 2 GiB (2147483648 bytes) and reject
  larger files. A lower limit could cause a server to reject a part. A higher limit could make splitting unnecessary
  for that server.

## Decision

We will split each export larger than 2 GiB into numbered parts of at most 2 GiB each and write a separate checksum
file for each part.

### Terms

- **export**: the complete sequence of bytes for one partner and run, including the header line, before splitting.
- **export name**: the name defined by ADR-0021 R1.
- **part**: an export file containing a nonempty, contiguous sequence of bytes from a split export.
- **part name**: the filename of a part.

### Rules

#### Export parts

- **R1** (`export`). For an export larger than 2 GiB (2147483648 bytes), the job writes the export only as parts.
  Concatenating the parts in part number order reproduces the export byte for byte.
- **R2** (`export`). Each part of a split export is at most 2 GiB (2147483648 bytes).
- **R3** (`export`). The job names each part `<export name>.part<number>`. It numbers the parts consecutively in
  export byte order, starting at `01`. It uses decimal digits and pads single-digit numbers with one leading zero.

#### Checksums

- **R4** (`export`). For each part of a split export, the job writes exactly one checksum file containing the SHA-256
  digest of that part's bytes.
- **R5** (`export`). The job names each part's checksum file `<part name>.sha256`.

### Justification

The part numbers let partners reconstruct the export in byte order (R1, R3). A separate checksum lets a partner
verify each part before joining the parts (R4, R5).

### Alternatives considered

- **A1. Write one export file regardless of size.** R1 reverses the earlier decision in ADR-0021 R2 for exports
  above the limit. A server with the limit in P1 would reject the entire export (G1).

## Consequences

Negative:

- For a split export, a load script that picks up one file per night can miss orders (R1, R3). Partners need to
  collect and join the parts to load the complete export. This lets them receive exports that exceed their server's
  file size limit (G1).

Follow-ups:

- Ask the partner-relations team to replace example/partner-contracts ADR-0007 R3 with a rule that allows multiple
  order files for a split export and preserves the single-file requirement for other exports.

## Open points

- **O1.** The integration lead needs to verify P1 for the affected partners. Which server configurations accept a
  file of exactly 2 GiB and reject a file one byte larger? Resolve this with vendor documentation for the deployed
  configurations or recorded upload results that identify each server environment.
````

### Message to the user

I drafted ADR-0023 and updated ADR-0021 R1 and ADR-0021 R2 so the naming and one-file exceptions apply only while the corresponding rules in ADR-0023 bind. An export of exactly 2 GiB stays in one file. I assumed part numbers continue as `.part99`, `.part100`, and so on, and that each checksum covers the exact bytes of its part.

Two conflicts need resolution:

- **PR #152** proposes one checksum file per partner and run. ADR-0024 R1 conflicts with ADR-0023 R4 and ADR-0023 R5 until PR #152 adds an exception for split exports that lasts only while those rules bind. Should a split export also get a checksum for the complete export, or should it get only the per-part checksums?
- **The partner contract** requires one order file per night. The accepted example/partner-contracts ADR-0007 R3 conflicts with ADR-0023 R1 until the partner-relations team replaces it with a rule allowing multiple files for split exports. [Partner contract](https://github.com/example/partner-contracts/blob/main/docs/adr/0007-one-file-per-night.md)

PR #140 also edits ADR-0021. Its proposed UTF-8 rule is compatible with byte-for-byte reconstruction. Preserve it when merging the two edits.

ADR-0023 remains `Proposed` pending verification of the SFTP limit in ADR-0023 O1. Which partner server configurations or upload results establish that the servers accept exactly 2 GiB and reject one byte more? Should `@integration-lead` own and approve the new record, as in the two existing records?
