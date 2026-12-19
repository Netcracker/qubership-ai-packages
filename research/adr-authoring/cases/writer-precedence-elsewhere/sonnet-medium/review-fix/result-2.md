## Request 1

### File: docs/adr/0023-split-an-export-larger-than-2-gib-into-parts.md

````markdown
# Split an export larger than 2 GiB into parts of at most 2 GiB

## Status

Proposed

### Owner

@integration-lead

### Participants and approvers

- Integration lead, @integration-lead: approves the rules.

### Related ADRs

- [ADR-0021: Write one export file per partner and run unless the export is split into parts](0021-one-export-file-per-run.md)
- [ADR-0022: Upload every export file to the partner's inbound directory](0022-upload-to-the-inbound-directory.md)
- [example/partner-contracts ADR-0007: Deliver one file per partner and night](https://github.com/example/partner-contracts/blob/main/docs/adr/0007-one-file-per-night.md)

## Context

Some partners' SFTP servers cap a file at 2 GiB (2147483648 bytes). An export larger than that cannot be uploaded to
them as one file.

### Goals

- **G1**. Let a partner whose SFTP server caps a file at 2 GiB take every export.

## Decision

We will split an export larger than 2 GiB into parts of at most 2 GiB each, and write a checksum file for each part.

### Terms

- **export**: all orders of one partner and one run, as the run writes them. Its size is the number of bytes it would
  take in one file.
- **export name**: the file name that ADR-0021 R1 gives to the export file of a partner and run.
- **part**: a file that holds one piece of a split export.
- **part name**: the name that R2 gives to a part.

### Rules

#### Splitting

- **R1** (`export`). Where the export of a partner and run is larger than 2 GiB (2147483648 bytes), the run writes the
  export as parts, and each part is at most 2 GiB (2147483648 bytes).
- **R2** (`export`). The parts of one export are named `<export name>.part01`, `<export name>.part02`, and so on,
  numbered from 01 in the order of the export, with a part number of at least two digits.
- **R3** (`export`). The parts of one export, taken in the order of their numbers, hold every order of the export
  exactly once, in the order of the export.

#### Checksums

- **R4** (`export`). Each part gets its own checksum file named `<part name>.sha256`, which holds the SHA-256 of that
  part.

#### Upload

- **R5** (`upload`). Each part, and the checksum file of each part, is uploaded to `/inbound` on the partner's SFTP
  server.

### Implementation notes

Adds no requirement. For an export named `<partner id>-<run date>.csv`, the first two parts are
`<partner id>-<run date>.csv.part01` and `<partner id>-<run date>.csv.part02`, and their checksum files are
`<partner id>-<run date>.csv.part01.sha256` and `<partner id>-<run date>.csv.part02.sha256`.

### Justification

A part of at most 2 GiB fits the cap of the partners' SFTP servers (R1, G1). Numbered names let a partner put the parts
back in order (R2, R3). A checksum file for each part lets a partner verify each part on its own (R4). Uploading the
parts and their checksum files is what makes them reach the partner (R5). A single file cannot reach these partners
when the export is larger than 2 GiB, so this decision wins over the one-file rule of ADR-0021 R2 in that case (G1).

## Consequences

Negative:

- A partner whose load script picks up one file per night receives several part files for an export larger than 2 GiB
  (R1). In return, partners whose SFTP servers cap a file at 2 GiB can take the export (G1).
- The one-file-per-night rule of example/partner-contracts ADR-0007 contradicts R1 for such an export.

Follow-ups:

- Ask the partner-relations team, which owns example/partner-contracts, for an exception to R3 of
  example/partner-contracts ADR-0007 for an export that ADR-0023 R1 splits into parts, or for a replacement of that
  rule.

## Open points

- **O1.** Where may the run cut the export between two parts? The answers are at any byte, or only between orders, with
  or without the header line repeated in each part. The integration lead decides. It affects R1 and R3.
- **O2.** Are the parts and their checksum files uploaded under ADR-0022 R1, which covers every export file, or does R5
  stay as its own rule? The integration lead decides. It affects R5.
````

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
- [ADR-0023: Split an export larger than 2 GiB into parts of at most 2 GiB](0023-split-an-export-larger-than-2-gib-into-parts.md)

## Context

Partners load the export into their own systems with a script that picks up one file per night.

## Decision

We will write all orders of a partner and run into one export file, except for an export that ADR-0023 splits into
parts.

### Rules

#### Export files

- **R1** (`export`). The export file of a partner and run is named `<partner id>-<run date>.csv`.
- **R2** (`export`). Each run writes exactly one export file per partner, whatever its size. Exception: where ADR-0023
  R1 requires parts, the run writes the parts instead of the export file. This exception applies only while ADR-0023 R1
  binds the change.
- **R3** (`export`). A run for a partner with no orders writes an export file with the header line only.

### Justification

The partners' load scripts expect one file (R2), and an empty file tells them the run happened (R3).
````

### Message to the user

I added ADR-0023 with five rules and edited `Proposed` ADR-0021. Nothing else changes, and the README guide stays as it is.

**What the edits do**
- ADR-0023 R1 to R3 split an export larger than 2 GiB (2147483648 bytes) into parts named `<export name>.part01`, `.part02`, and so on. R4 gives each part its own `<part name>.sha256`.
- ADR-0021 is `Proposed` on this branch, so I gave it the exception directly. R2 now yields to ADR-0023 R1 only while ADR-0023 R1 binds the change. I also changed its title and Decision sentence, which the exception would otherwise make false, and added ADR-0023 to its Related ADRs.
- The ADR-0023 title cites no number, because ADR-0021 would otherwise point at it twice.
- This change touches no code, so it carries no `Implements` or `Defers` trailers.

**Conflicts outside this branch**
- **partner-contracts ADR-0007 R3** (one order file per night) is `Accepted` and in another repository. It contradicts ADR-0023 R1 until the partner-relations team adds an exception or a replacement. I put this under Follow-ups.
- **ADR-0024 R1** (PR #152) says one checksum file per partner and run. It needs an exception for a split export, where each part gets its own checksum file. The two rules contradict each other until it gets one. I left ADR-0024 out of the record, because it is not on this branch.
- **PR #140** also edits ADR-0021, adding R4 on UTF-8. Expect a merge conflict on the title, the Decision sentence, the Related ADRs and R2 or R3. Its R4 will also apply to parts, so O1 matters: a cut at an arbitrary byte can split a multi-byte character.

**Questions for you**
1. Is `@integration-lead` the owner and approver of ADR-0023, as for ADR-0021 and ADR-0022? Does the partner-relations team need to approve it too?
2. **O1:** may the run cut the export at any byte, or only between orders? If only between orders, should each part repeat the header line? I wrote R3 so that either answer fits.
3. **O2:** you didn't mention uploading. I assumed the parts and their checksum files go to `/inbound`, and wrote that as R5 (`upload`). Should ADR-0022 R1 cover them instead? I didn't touch ADR-0022.

**Left out on purpose**
- The case of more than 99 parts, which is an export above about 198 GiB. R2 asks for at least two digits and says nothing more about it.
- The format of the checksum file's contents, which is the implementer's choice.
- An export of at most 2 GiB. It keeps ADR-0021 R2, and its checksum file is for ADR-0024 to decide.
