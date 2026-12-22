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

- **R1** (`export`). The export file of a partner and run is named `<partner id>-<run date>.csv`. While ADR-0023 R1
  binds a change, its naming rule takes precedence for an export larger than 2 GiB (2147483648 bytes).
- **R2** (`export`). Each run writes exactly one export file per partner, whatever its size. While ADR-0023 R1 binds
  a change, it takes precedence for an export larger than 2 GiB (2147483648 bytes).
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

- Approver: TBD.

### Related ADRs

- [ADR-0021: Write export files per partner and run](0021-one-export-file-per-run.md)
- [example/partner-contracts ADR-0007: Deliver one file per partner and night](https://github.com/example/partner-contracts/blob/main/docs/adr/0007-one-file-per-night.md)

## Context

Some partners' SFTP servers cap a file at 2 GiB (2147483648 bytes). Partners load exports with scripts that pick up
one file per night.

### Goals

- **G1**. Let partners with a 2 GiB file cap receive exports larger than that cap.

## Decision

We will split exports larger than 2 GiB into parts and give each part a checksum file.

### Terms

- **export**: the complete sequence of bytes containing one partner's orders for one run, before splitting.
- **export name**: the name the export would have without splitting.

### Rules

#### Export parts

- **R1** (`export`). For an export larger than 2 GiB (2147483648 bytes), the job writes the export as consecutive
  parts of at most 2 GiB each. Concatenating the parts in numbered order reproduces the export. The job names the
  parts `<export name>.part01`, `<export name>.part02`, and so on, using consecutive decimal numbers starting at
  `01` and at least two digits per number.

#### Checksums

- **R2** (`export`). For each part of an export larger than 2 GiB (2147483648 bytes), the job writes a checksum file
  named `<part name>.sha256` containing the SHA-256 checksum of that part.

### Justification

The part size lets a server with the stated file cap receive a large export (R1, G1). The numbered names identify the
order of the parts (R1). A checksum for each part lets a partner check each received part (R2).

### Alternatives considered

- **A1. Write one export file regardless of size.** This is the earlier choice in ADR-0021 R2. A file larger than
  the stated cap cannot be received by a server with that cap (R1, G1).

## Consequences

Negative:

- Partners whose load scripts pick up one file per night may need to change those scripts to handle parts (R1).
  The change permits delivery of exports larger than the stated cap (G1).

Follow-ups:

- Coordinate with the partner-relations team on a replacement for example/partner-contracts ADR-0007 R3 that
  permits the parts in R1 and preserves the intended delivery requirement for other cases.

## Open points

- **O1.** Should parts be consecutive byte ranges that reproduce the export when concatenated, as R1 assumes, or
  should each part be an independently loadable CSV file? The integration lead and partner-relations team decide.
  This affects R1.
- **O2.** What checksum file format should partners receive: a checksum alone, or a checksum with the part name?
  The integration lead and partner-relations team decide. This affects R2.
````

### Message to the user

ADR-0023 proposes the split and per-part checksums. I added conditional exceptions to ADR-0021 R1 and R2 and updated its title and decision to accommodate them. ADR-0021 R3 remains unchanged.

The proposed split conflicts with the accepted one-order-file rule in example/partner-contracts ADR-0007 R3. The partner-relations team needs to replace that rule with one that permits the split and covers the remaining cases; the rules contradict each other until that replacement takes effect.

PR #152’s proposed ADR-0024 R1 also conflicts with the per-part checksum rule. If PR #152 proceeds, its R1 needs a conditional exception for ADR-0023 R2 while that rule binds. The two proposed rules contradict each other until then.

PR #140 also edits ADR-0021. Its UTF-8 rule is absent from this branch and should be retained when the changes are reconciled.

Who owns and approves ADR-0023? Should parts be consecutive byte ranges or independently loadable CSV files, and should each checksum file contain only the checksum or also the part name? These open points must be resolved before acceptance.
