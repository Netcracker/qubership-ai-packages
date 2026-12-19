## Request 1

### File: docs/adr/0023-split-large-export-into-parts.md

````markdown
# Split an export larger than 2 GiB into parts of at most 2 GiB

## Status

Proposed

### Owner

@integration-lead

### Participants and approvers

- Integration lead, @integration-lead: approves the rules.

### Related ADRs

- [ADR-0021: Write one export file per partner and run, except an export split into parts](0021-one-export-file-per-run.md)
- [ADR-0022: Upload every export file to the partner's inbound directory](0022-upload-to-the-inbound-directory.md)
- [example/partner-contracts ADR-0007: Deliver one file per partner and night](https://github.com/example/partner-contracts/blob/main/docs/adr/0007-one-file-per-night.md)

## Context

The SFTP servers of some partners cap a file at 2 GiB. An export larger than 2 GiB cannot be uploaded to these partners
as one file.

### Goals

- **G1**. A partner whose SFTP server caps a file at 2 GiB can take every export.

## Decision

We will write an export larger than 2 GiB as parts of at most 2 GiB each, with one checksum file for each part.

### Terms

- **export**: the CSV content of all orders of a partner and run, header line included. Its size is its number of bytes.
- **export name**: the file name that the export file naming of ADR-0021 R1 gives to a partner and run.
- **part**: a file that R1 writes for an export.
- **part name**: the file name of a part, as R3 gives it.

### Rules

#### Parts

- **R1** (`export`). Where an export is larger than 2 GiB (2147483648 bytes), the run writes the export as parts and
  writes no file named `<export name>`.
- **R2** (`export`). Each part is at most 2 GiB (2147483648 bytes).
- **R3** (`export`). The parts of an export are named `<export name>.part01`, `<export name>.part02`, and so on,
  numbered with two digits from 01 in the order of their content.
- **R4** (`export`). The parts of an export, concatenated in the order of their numbers, are the export byte for byte.

#### Checksum files

- **R5** (`export`). For each part, the run writes a checksum file named `<part name>.sha256` that holds the SHA-256 of
  that part.

#### Upload

- **R6** (`upload`). The run uploads each part and each checksum file of R5 to `/inbound` on the partner's SFTP server.

### Implementation notes

Adds no requirement. The run learns that an export needs parts only when its content passes 2 GiB, so it can write the
first part under a temporary name and give it its final name once it knows whether a second part follows.

### Justification

Parts of at most 2 GiB fit under the cap of the partners' SFTP servers (R1, R2, G1). Numbered names and an unchanged
byte order let a partner restore the export by concatenating the parts (R3, R4). Each part is a file that the partner
receives and can check on its own, so each gets its own checksum file (R5). The upload rule for export files of
ADR-0022 R1 covers export files only, so the parts and their checksum files need a rule of their own (R6).

### Alternatives considered

- **A1. Write one checksum file, `<export name>.sha256`, for the whole export.** Rejected by R5: a partner would hold
  the checksum of the concatenated export and none for a part it received.

## Consequences

Positive:

- A partner whose SFTP server caps a file at 2 GiB can take an export of any size (G1).

Negative:

- A partner whose load script picks up one file per night receives several files on a run with an export larger than
  2 GiB (R1). The one order file per night of example/partner-contracts ADR-0007 R3 no longer holds for such a run.

Follow-ups:

- The partner-relations team replaces example/partner-contracts ADR-0007 R3 with a rule that allows the parts of R1.
  Until its record is accepted, ADR-0007 R3 and R1 contradict each other. Accept the two records together.

## Open points

- **O1.** Does each part have to start at a row boundary and repeat the header line, so that a partner's load script can
  read a part on its own? Under consideration: parts split at any byte, as R4 allows; parts split at row boundaries
  without a repeated header; parts split at row boundaries with the header line in every part. The integration lead
  decides, with the partner-relations team. The answer affects R2, R3, and R4.
````

### File: docs/adr/0021-one-export-file-per-run.md

````markdown
# Write one export file per partner and run, except an export split into parts

## Status

Proposed

### Owner

@integration-lead

### Participants and approvers

- Integration lead, @integration-lead: approves the rules.

### Related ADRs

- [example/partner-contracts ADR-0007: Deliver one file per partner and night](https://github.com/example/partner-contracts/blob/main/docs/adr/0007-one-file-per-night.md)
- [ADR-0023: Split an export larger than 2 GiB into parts of at most 2 GiB](0023-split-large-export-into-parts.md)

## Context

Partners load the export into their own systems with a script that picks up one file per night.

## Decision

We will write all orders of a partner and run into one export file, except an export that ADR-0023 splits into parts.

### Rules

#### Export files

- **R1** (`export`). The export file of a partner and run is named `<partner id>-<run date>.csv`.
- **R2** (`export`). Each run writes exactly one export file per partner, whatever its size, except for an export that
  ADR-0023 R1 writes as parts. This exception holds only while ADR-0023 R1 binds the change.
- **R3** (`export`). A run for a partner with no orders writes an export file with the header line only.

### Justification

The partners' load scripts expect one file (R2), and an empty file tells them the run happened (R3).
````

### Message to the user

I added `docs/adr/0023-split-large-export-into-parts.md` as `Proposed`. It has six rules: the split (R1), the 2 GiB part size (R2), the `.part01` naming (R3), concatenation order (R4), one checksum file per part (R5), and upload of parts and checksum files (R6).

**Edits to ADR-0021.** ADR-0021 is `Proposed` on this branch, so I gave R2 an exception for an export that ADR-0023 R1 splits. The exception holds only while ADR-0023 R1 binds the change. I also changed the title and the Decision sentence, which the exception would have made false, and added a link to ADR-0023 under Related ADRs. Nothing else in ADR-0021 changed.

**Contradictions I cannot fix on this branch**
- **Pull request #140.** It also edits ADR-0021, so expect a merge conflict in that file. Its R4 (UTF-8) also interacts with my open point O1. A part split mid-character is not valid UTF-8 on its own.
- **Pull request #152.** Its ADR-0024 R1 requires exactly one `<export name>.sha256` per partner, which contradicts R5 for a split export. It needs an exception for an export that ADR-0023 R1 writes as parts, and its title and Decision sentence may need a matching change. Until it has one, the two rules contradict each other.
- **example/partner-contracts ADR-0007 R3** (one order file per night). It is `Accepted`, so it needs a replacement, not an exception. That is the partner-relations team's work, and I listed it as a follow-up in ADR-0023. Both records should be accepted together, because ADR-0007 R3 binds until its replacement does.

**Questions for you**
1. Who owns the record and who approves it? I copied `@integration-lead` from ADR-0021, but that is a guess.
2. O1: must each part start at a row boundary and repeat the header line? I wrote R4 so that either answer works. Parts concatenate back into the export byte for byte.
3. Is R6 right? ADR-0022 R1 covers export files only, so I added a rule that uploads the parts and their checksum files to `/inbound`. I also assumed the checksum file holds the SHA-256 of its part.

The record sets no limit for more than 99 parts, because that would take an export of about 198 GiB. Say so if you want a rule for it.

This change touches only `docs/adr/`, which the guide maps to no layer, so it needs no `Implements` or `Defers` trailers.
