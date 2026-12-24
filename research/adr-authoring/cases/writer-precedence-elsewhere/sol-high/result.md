## Request 1

### File: docs/adr/0023-split-exports-larger-than-2-gib.md

````markdown
# Split exports larger than 2 GiB into parts and write a checksum file for each part

## Status

Proposed

### Owner

@integration-lead

### Participants and approvers

- Integration lead, @integration-lead, approves the rules.

### Related ADRs

- [ADR-0021: Write one export file per partner and run by default](0021-one-export-file-per-run.md)
- [example/partner-contracts ADR-0007: Deliver one file per partner and night](https://github.com/example/partner-contracts/blob/main/docs/adr/0007-one-file-per-night.md)

## Context

The nightly job exports each partner's orders and uploads the export to the partner's SFTP server.

### Goals

- **G1**. Let partners receive a full night's export even when their SFTP servers limit the size of each file.

### Premises

- **P1** (R1). The partners' SFTP servers that prompted this decision accept files up to and including 2 GiB
  (2147483648 bytes). If a server accepts smaller files only, it can reject a part that meets R1.

## Decision

We will split each export larger than 2 GiB into numbered parts and write a separate checksum file for each part.

### Terms

- **export**: the complete sequence of bytes for one partner and run before the job splits it.
- **export name**: the name that ADR-0021 R1 assigns to the export.
- **part**: one export file that the job writes when it splits an export under R1.
- **part name**: the filename that R2 assigns to a part.

### Rules

#### Export parts

- **R1** (`export`). When an export exceeds 2 GiB (2147483648 bytes), the job writes it as two or more parts,
  each containing at least one byte and at most 2 GiB (2147483648 bytes). Concatenating the parts in part number
  order reproduces the export byte for byte.
- **R2** (`export`). The job names each part `<export name>.part<number>`. It numbers the parts in export order
  from `01`, increasing by one for each part. It writes the number in decimal with at least two digits, padding
  single-digit numbers with a leading zero.

#### Checksums

- **R3** (`export`). For each part, the job writes exactly one checksum file named `<part name>.sha256` containing
  the SHA-256 digest of that part's bytes.

### Alternatives considered

- **A1. Write one export file per partner and run regardless of size.** R1 reverses the earlier decision in
  ADR-0021 R2 for exports above the limit. A server with the limit in P1 would reject the entire file (G1).

## Consequences

Negative:

- A partner's load script that picks up one file per night can miss orders from a split export (R1, R2).
  Partners need to adapt those scripts to receive exports that exceed the server's file size limit (G1).

Follow-ups:

- Ask the partner-relations team to supersede the file count rule in example/partner-contracts ADR-0007 R3.
  The replacement needs to allow multiple order files for a split export and retain the one-file rule for
  other nights.

## Open points

- **O1.** Can @integration-lead verify P1 for each affected partner? A server specification or a recorded upload
  test that identifies the server and its configuration must show that it accepts a file of exactly 2 GiB
  (2147483648 bytes) and rejects a larger file.
- **O2.** Should the job upload each part's checksum file alongside the part or keep it locally?
  @integration-lead decides whether R3 also needs an upload requirement.
````

### File: docs/adr/0021-one-export-file-per-run.md

````markdown
# Write one export file per partner and run by default

## Status

Proposed

### Owner

@integration-lead

### Participants and approvers

- Integration lead, @integration-lead, approves the rules.

### Related ADRs

- [example/partner-contracts ADR-0007: Deliver one file per partner and night](https://github.com/example/partner-contracts/blob/main/docs/adr/0007-one-file-per-night.md)
- [ADR-0023: Split exports larger than 2 GiB into parts and write a checksum file for each part](0023-split-exports-larger-than-2-gib.md)

## Context

Partners load the export into their own systems with a script that picks up one file per night.

## Decision

We will write all orders of a partner and run into one export file by default.

### Rules

#### Export files

- **R1** (`export`). The export name for a partner and run is `<partner id>-<run date>.csv`. The job uses the
  export name as the filename of each export file. For parts of a split export, ADR-0023 R2 takes precedence
  over this filename rule only while ADR-0023 R2 binds the change.
- **R2** (`export`). Each run writes exactly one export file per partner, whatever its size. For an export
  larger than 2 GiB (2147483648 bytes), ADR-0023 R1 takes precedence only while ADR-0023 R1 binds the change.
- **R3** (`export`). A run for a partner with no orders writes an export file with the header line only.

### Justification

The partners' load scripts expect one file (R2), and an empty file tells them the run happened (R3).
````

### Message to the user

I drafted ADR-0023 and updated the title, decision, ADR-0021 R1, and ADR-0021 R2 to give the part names and file count precedence only while the corresponding rules bind. Both records are `Proposed`. The repository’s guide makes `Accepted` records binding.

Two conflicts need action outside this branch.

- **PR #152** needs an exception in ADR-0024 R1 for split exports while ADR-0023 R3 binds the change. Until then, the two rules contradict each other on the number of checksum files.
- **The partner-relations team** needs to supersede the accepted rule in example/partner-contracts ADR-0007 R3. Until its replacement permits multiple order files for split exports, it contradicts ADR-0023 R1.

PR #140 also edits ADR-0021. When merging the changes, keep the UTF-8 rule as ADR-0021 R4.

Who should own and approve ADR-0023? I used `@integration-lead` from the existing records. Can you provide the server specifications or upload test results for ADR-0023 P1? Should the job upload each checksum file alongside its part or keep it locally? Those last two questions block acceptance.
