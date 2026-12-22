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
- [ADR-0023: Split large exports into parts](0023-split-large-exports-into-parts.md)

## Context

Partners load the export into their own systems with a script that picks up one file per night.

## Decision

We will write all orders of a partner and run into one export file, except for large exports covered by ADR-0023 R1.

### Rules

#### Export files

- **R1** (`export`). The export file of a partner and run is named `<partner id>-<run date>.csv`. When ADR-0023 R2 binds a change, its naming rule takes precedence for parts.
- **R2** (`export`). Each run writes exactly one export file per partner, whatever its size. When ADR-0023 R1 binds a change, its splitting rule takes precedence for exports larger than 2 GiB.
- **R3** (`export`). A run for a partner with no orders writes an export file with the header line only.

### Justification

The partners' load scripts expect one file (R2), and an empty file tells them the run happened (R3).
````

### File: docs/adr/0023-split-large-exports-into-parts.md

````markdown
# Split large exports into parts

## Status

Proposed

### Owner

@integration-lead

### Participants and approvers

- Integration lead, @integration-lead: approves the rules.

### Related ADRs

- [ADR-0021: Write one export file per partner and run, except for large exports](0021-one-export-file-per-run.md)
- [example/partner-contracts ADR-0007: Deliver one file per partner and night](https://github.com/example/partner-contracts/blob/main/docs/adr/0007-one-file-per-night.md)

## Context

Some partners' SFTP servers cap individual files at 2 GiB (2147483648 bytes). Partners use scripts to load their nightly exports.

## Decision

We will split exports larger than 2 GiB into parts and write a checksum file for each part.

### Terms

- **Export**: the complete sequence of bytes for one partner and run before splitting.
- **Part**: one file containing a consecutive portion of a split export.

### Rules

#### Export parts

- **R1** (`export`). For an export larger than 2 GiB (2147483648 bytes), the job writes multiple parts, each at most 2 GiB. Concatenating the parts in sequence yields the complete export byte for byte.
- **R2** (`export`). For an export larger than 2 GiB, the job names its parts `<export name>.part01`, `<export name>.part02`, and so on, using consecutive decimal sequence numbers starting at 1 and padded to at least two digits.
- **R3** (`export`). For each part of an export larger than 2 GiB, the job writes a checksum file named `<part name>.sha256` containing the SHA-256 checksum of that part.

### Justification

Splitting keeps each part within the file-size cap of the affected SFTP servers (R1). Sequential names identify the order needed to reconstruct an export (R2). A checksum for each part lets a partner check that part independently (R3).

### Alternatives considered

- **A1. Write the complete export as one file.** This preserves the approach in ADR-0021 R2, but a file larger than the server's cap cannot be uploaded to an affected server. R1 rejects this approach for large exports.

## Consequences

Negative:

- A partner's load script may need to recognize and reassemble parts before loading a large export (R1, R2).
- Each part needs a separate checksum check (R3).

Follow-ups:

- Ask the partner-relations team to update example/partner-contracts ADR-0007 R3 to permit parts for exports larger than 2 GiB. Until that accepted rule is changed, it conflicts with R1.

## Open points

- **O1.** Should parts split only at CSV record boundaries, or may they split at any byte? The integration lead decides. This affects R1, particularly when a CSV record exceeds 2 GiB.
- **O2.** What format should the checksum file use: a hexadecimal digest alone, or a digest with the part name? The integration lead decides. This affects R3.
````

### Message to the user

ADR-0023 proposes the split and per-part checksums. I added conditional exceptions to ADR-0021 R1 and R2 and updated its title and decision to reflect them. Both records remain Proposed, so their rules do not bind changes under the reading guide’s default status policy.

The accepted `example/partner-contracts` ADR-0007 R3 conflicts with splitting until the partner-relations team replaces or amends that rule to allow parts. PR #152’s proposed ADR-0024 R1 also conflicts with a checksum per part; if that record merges, it needs an exception for ADR-0023 R3 while that rule binds. PR #140 also edits ADR-0021, so its UTF-8 rule and these exceptions will need to be retained when the branches are reconciled.

Should parts split only at CSV record boundaries, including a decision for a record larger than 2 GiB, or may they split at any byte? Should a checksum file contain only the hexadecimal digest or also the part name? These open points keep ADR-0023 Proposed until the integration lead resolves them.
