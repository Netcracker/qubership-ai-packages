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

- [ADR-0023: Split exports larger than 2 GiB](0023-split-exports-larger-than-2-gib.md)
- [example/partner-contracts ADR-0007: Deliver one file per partner and night](https://github.com/example/partner-contracts/blob/main/docs/adr/0007-one-file-per-night.md)

## Context

Partners load the export into their own systems with a script that picks up one file per night.

## Decision

We will write the orders of a partner and run into export files.

### Rules

#### Export files

- **R1** (`export`). The export file of a partner and run is named `<partner id>-<run date>.csv`. While ADR-0023 R2 binds the change, the names of parts of a split export follow ADR-0023 R2.
- **R2** (`export`). Each run writes exactly one export file per partner, whatever its size. While ADR-0023 R1 binds the change, an export larger than 2 GiB follows ADR-0023 R1 instead.
- **R3** (`export`). A run for a partner with no orders writes an export file with the header line only.

### Justification

The partners' load scripts expect one file (R2), and an empty file tells them the run happened (R3).
````

### File: docs/adr/0023-split-exports-larger-than-2-gib.md

````markdown
# Split exports larger than 2 GiB

## Status

Proposed

### Owner

@integration-lead

### Participants and approvers

- Integration lead, @integration-lead: approves the rules.

### Related ADRs

- [ADR-0021: Write export files per partner and run](0021-one-export-file-per-run.md)
- [example/partner-contracts ADR-0007: Deliver one file per partner and night](https://github.com/example/partner-contracts/blob/main/docs/adr/0007-one-file-per-night.md)

## Context

Some partners' SFTP servers limit a file to 2 GiB (2147483648 bytes). Partner load scripts pick up one file per night.

## Decision

We will split an export larger than 2 GiB into parts and write a checksum file for each part.

### Terms

- **Export name**: the name the export would have under ADR-0021 R1 before a part suffix is added.
- **Part**: an export file containing a consecutive portion of a split export.

### Rules

#### Export parts

- **R1** (`export`). For a partner and run whose export is larger than 2 GiB (2147483648 bytes), the job writes the export as multiple parts, each at most 2 GiB. Concatenating the parts in sequence produces the complete export byte for byte.
- **R2** (`export`). For a split export, the job names each part `<export name>.part<n>`, where `<n>` starts at `01` and increases by one for each successive part, using at least two digits.

#### Checksums

- **R3** (`export`). For each part of a split export, the job writes one checksum file named `<part name>.sha256` containing the SHA-256 checksum of that part.

### Justification

Parts within the server limit can be uploaded to partners with a 2 GiB file cap (R1). Sequence numbers let a recipient order the parts (R2). A checksum for each part lets a recipient check each file independently (R3).

### Alternatives considered

- **A1. Write one export file regardless of size.** Rejected by R1: an export above the limit cannot be uploaded to a server with that limit.

## Consequences

Negative:

- Partner load scripts that expect one file need to handle parts for exports larger than 2 GiB (R1, R2).

Follow-ups:

- Ask the partner-relations team to replace the delivery-count rule of example/partner-contracts ADR-0007 R3 with rules that cover both split and unsplit exports.

## Open points

- **O1.** Should part boundaries be limited to CSV record boundaries, or may they occur at any byte? The integration lead decides; the answer affects R1.
- **O2.** After part `99`, should numbering continue with `100`, or should another naming scheme apply? R2 assumes `100`. The integration lead decides; the answer affects R2.
````

### Message to the user

I drafted ADR-0023 and added conditional exceptions to ADR-0021 R1 and R2. PR #140 also edits ADR-0021, so coordinate the changes when merging; its UTF-8 rule remains applicable.

The proposed split conflicts with the accepted delivery-count rule in `example/partner-contracts ADR-0007 R3`. The partner-relations team needs to replace that rule with rules covering both split and unsplit exports. Until then, the rules contradict each other.

PR #152’s proposed ADR-0024 R1 also conflicts with ADR-0023 R3 for split exports. It needs a conditional exception pointing to ADR-0023 R3 while that rule binds; until then, the rules contradict each other.

Should parts end only at CSV record boundaries, or can a boundary fall at any byte? After `.part99`, should numbering continue with `.part100`?
