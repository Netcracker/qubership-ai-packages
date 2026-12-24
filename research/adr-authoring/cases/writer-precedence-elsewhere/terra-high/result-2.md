## Request 1

### File: docs/adr/0021-one-export-file-per-run.md

````markdown
# Write exports per partner and run

## Status

Proposed

### Owner

@integration-lead

### Participants and approvers

- Integration lead, @integration-lead: approves the rules.

### Related ADRs

- [example/partner-contracts ADR-0007: Deliver one file per partner and night](https://github.com/example/partner-contracts/blob/main/docs/adr/0007-one-file-per-night.md)

## Context

Partners load the export into their own systems with a script that picks up one file per night.

## Decision

We will write the orders of a partner and run into an export.

### Rules

#### Export files

- **R1** (`export`). The export file of a partner and run is named `<partner id>-<run date>.csv`. The naming rule in ADR-0023 R2 is an exception while ADR-0023 R2 binds the change.
- **R2** (`export`). Each run writes exactly one export file per partner, whatever its size. The splitting rule in ADR-0023 R1 is an exception while ADR-0023 R1 binds the change.
- **R3** (`export`). A run for a partner with no orders writes an export file with the header line only.

### Justification

The partners' load scripts expect one file (R2), and an empty file tells them the run happened (R3).
````

### File: docs/adr/0023-split-large-exports.md

````markdown
# Split exports larger than 2 GiB into parts

## Status

Proposed

### Owner

TBD

### Participants and approvers

- TBD: approves the rules.

### Related ADRs

- [ADR-0021: Write exports per partner and run](0021-one-export-file-per-run.md)
- [ADR-0022: Upload every export file to the partner's inbound directory](0022-upload-to-the-inbound-directory.md)
- [ADR-0024: One checksum file per run, proposed in PR #152](https://github.com/example/order-export/pull/152/files)
- [example/partner-contracts ADR-0007: Deliver one file per partner and night](https://github.com/example/partner-contracts/blob/main/docs/adr/0007-one-file-per-night.md)

## Context

Some partners' SFTP servers cap a file at 2 GiB (2147483648 bytes).

## Decision

We will split exports larger than 2 GiB into parts and write a checksum file for each part.

### Terms

- **Export name**: the name the export would have as a single file.
- **Part**: one file containing a portion of a split export.

### Rules

#### Export parts

- **R1** (`export`). When an export is larger than 2 GiB (2147483648 bytes), the job writes it as multiple parts, each no larger than 2 GiB.
- **R2** (`export`). For a split export, the job names its parts `<export name>.part01`, `<export name>.part02`, and so on, using consecutive numbers starting at 1 and at least two digits.
- **R3** (`export`). For each part of a split export, the job writes a checksum file named `<part name>.sha256` containing the SHA-256 checksum of that part.

### Alternatives considered

- **A1. Write one export file regardless of size.** This was the earlier decision in ADR-0021 R2. A file larger than 2 GiB cannot fit on a server with the stated cap (R1).

## Consequences

Negative:

- Partners' load scripts may need changes to process multiple parts (R1).

Follow-ups:

- Ask the partner-relations team to replace example/partner-contracts ADR-0007 R3 with a rule that permits split exports.

## Open points

- **O1.** How should the integration lead specify the contents of parts: should concatenating them in number order reproduce the original export byte for byte, or should each part be a standalone CSV with its own header and complete rows? This affects R1.
````

### Message to the user

I drafted ADR-0023 and added exceptions to ADR-0021 R1 and ADR-0021 R2. ADR-0023 is proposed; its rules and those exceptions do not bind until the record is accepted.

The split conflicts with the accepted example/partner-contracts ADR-0007 R3. The partner-relations team needs to replace that rule to permit split exports; the conflict remains until then.

ADR-0023 R3 also conflicts with ADR-0024 R1 in PR #152 for split exports. That proposed rule needs an exception for per-part checksum files if both records proceed. PR #140 also edits ADR-0021, so its UTF-8 rule will need to be retained when the changes are combined.

Who should own and approve ADR-0023? Should parts concatenate byte for byte into the original export, or should each be a standalone CSV with its own header and complete rows? The answer to the latter question blocks acceptance.
