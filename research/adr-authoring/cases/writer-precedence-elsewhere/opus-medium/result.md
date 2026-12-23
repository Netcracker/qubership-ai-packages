## Request 1

### File: docs/adr/0023-split-large-exports-into-parts.md

````markdown
# Split an export larger than 2 GiB into numbered parts of at most 2 GiB

## Status

Proposed

### Owner

<GitHub account of the owner>

### Participants and approvers

- Integration lead, @integration-lead: approves the rules.

### Related ADRs

- [ADR-0021: Write one export file per partner and run, except for a split export](0021-one-export-file-per-run.md)
- [ADR-0022: Upload every export file to the partner's inbound directory](0022-upload-to-the-inbound-directory.md)
- [example/partner-contracts ADR-0007: Deliver one file per partner and night](https://github.com/example/partner-contracts/blob/main/docs/adr/0007-one-file-per-night.md)

## Context

Some partners' SFTP servers refuse a file larger than 2 GiB (2147483648 bytes). Those partners cannot take an export
larger than that as one file. ADR-0021 R2 sets the number of export files per partner and run. For an export split under
R1, ADR-0021 R2 makes an exception.

## Decision

We will split an export larger than 2 GiB into numbered parts of at most 2 GiB each, and write a checksum file for each
part. A partner whose SFTP server caps a file at 2 GiB can then take every file of the export.

### Terms

- **export**: the bytes that the export file of a partner and run holds, or would hold if the run wrote it as one file.
- **export name**: the name that ADR-0021 R1, the naming rule for export files, gives the export file of the partner
  and run.
- **split export**: an export that R1 has a run write as parts.

### Rules

#### Parts

- **R1** (`export`). A run whose export for a partner is larger than 2147483648 bytes writes that export as parts of at
  most 2147483648 bytes each, and writes no export file for that partner.
- **R2** (`export`). The parts of a split export hold consecutive byte ranges of the export, so that concatenating the
  parts in the order of their numbers yields the export byte for byte.
- **R3** (`export`). A part of a split export is named `<export name>.partNN`, where `NN` is the part's number in two
  digits. The part that holds the start of the export is `01`, and each following part's number is one higher.

#### Checksums

- **R4** (`export`). For each part of a split export, the run writes a checksum file named `<part name>.sha256` that
  holds the SHA-256 of that part.

#### Upload

- **R5** (`upload`). Each part of a split export and each checksum file that R4 requires are uploaded to the directory
  that ADR-0022 R1 sets for export files.

### Implementation notes

Adds no requirement. Stream the export once, start a new part each time the current part reaches 2147483648 bytes, and
compute each part's SHA-256 while writing the part, so that no part is read twice.

### Justification

A partner whose SFTP server caps a file at 2 GiB can take every part (R1, R5) and every checksum file (R4, R5). Byte
ranges let a partner rebuild the export by concatenating the parts in name order (R2, R3). Two-digit numbers sort in the
same order as the parts (R3). A checksum per part lets a partner check each part on its own, before every part has
arrived (R4).

### Alternatives considered

- **A1. Write one export file per partner and run, whatever its size.** Rejected by R1: a partner whose SFTP server
  caps a file at 2 GiB cannot take an export larger than that.

## Consequences

Negative:

- A partner whose load script picks up one file per night has to concatenate or load the parts of a split export (R1,
  R2). In return, a partner whose SFTP server caps a file at 2 GiB receives every export.
- R1 splits the export for every partner, including partners whose SFTP servers take larger files. My proposal is to
  review this if such a partner asks for one file: the limit could become a setting per partner.

Follow-ups:

- Ask the partner-relations team for a record in example/partner-contracts that replaces
  example/partner-contracts ADR-0007 R3, the number of order files a partner receives per night, for a split export.

## Open points

- **O1.** R2 assumes that a part holds a byte range of the export, so a part can end in the middle of a line, and only
  the first part holds the header line. The other answer: each part is a CSV file of its own, made of the header line
  and whole lines, and holds at most 2147483648 bytes. The integration lead decides, after checking with the partners
  whose load scripts read the parts. Affects R1 and R2.
````

### File: docs/adr/0021-one-export-file-per-run.md

````markdown
# Write one export file per partner and run, except for a split export

## Status

Proposed

### Owner

@integration-lead

### Participants and approvers

- Integration lead, @integration-lead: approves the rules.

### Related ADRs

- [example/partner-contracts ADR-0007: Deliver one file per partner and night](https://github.com/example/partner-contracts/blob/main/docs/adr/0007-one-file-per-night.md)
- [ADR-0023: Split an export larger than 2 GiB into numbered parts of at most 2 GiB](0023-split-large-exports-into-parts.md)

## Context

Partners load the export into their own systems with a script that picks up one file per night.

## Decision

We will write all orders of a partner and run into one export file, unless ADR-0023 has the run split the export into
parts.

### Rules

#### Export files

- **R1** (`export`). The export file of a partner and run is named `<partner id>-<run date>.csv`.
- **R2** (`export`). Each run writes exactly one export file per partner, whatever its size, except for a partner whose
  export the run splits into parts under ADR-0023 R1. This exception holds only while ADR-0023 R1 binds the change.
- **R3** (`export`). A run for a partner with no orders writes an export file with the header line only.

### Justification

The partners' load scripts expect one file (R2), and an empty file tells them the run happened (R3).
````

### Message to the user

I added ADR-0023 in `docs/adr/0023-split-large-exports-into-parts.md` with the status `Proposed`.

**Changes to ADR-0021 (it's `Proposed` on this branch, so I edited it in place):**
- R2 now has an exception for an export split under ADR-0023 R1. The exception holds only while ADR-0023 R1 binds a change.
- I changed the title and the Decision sentence, because the exception made the old wording false.
- I added a link to ADR-0023 under Related ADRs.
- I left R1 and R3 as they were. Parts aren't export files in ADR-0023's terms, so the naming rule in R1 doesn't apply to them.

PR #140 also edits this file (it adds R4), so expect a merge conflict in the Rules section with whichever PR merges second.

**ADR-0022 needs no edit.** A split export writes no export file, so ADR-0022 R1 has nothing to upload in that case. ADR-0023 R5 uploads the parts and their checksum files to the same directory. ADR-0022 R2, the `.tmp` rename, already applies to any uploaded file.

**Rules that will contradict ADR-0023 until they get an exception or a replacement:**
- **PR #152, `docs/adr/0024-one-checksum-file-per-run.md` R1.** That rule requires exactly one checksum file per partner, named `<export name>.sha256`. That contradicts ADR-0023 R4 for a split export. ADR-0024 R1 needs an exception that points at ADR-0023 R4, and that exception should say it holds only while ADR-0023 R4 binds. The two rules contradict each other until then.
- **example/partner-contracts ADR-0007 R3.** That rule says a partner receives exactly one order file per night. That contradicts ADR-0023 R1. That record is `Accepted` and belongs to the partner-relations team, so it needs a replacing record for a split export, not an exception. I added this as a follow-up in ADR-0023. Until that replacement is accepted, a split export breaks the partner contract.

**Questions:**
1. Who owns ADR-0023? I wrote a placeholder under Owner, and I listed @integration-lead as the approver, as in ADR-0021 and ADR-0022.
2. Open point O1: should a part be a raw byte range of the export, or a complete CSV file of its own? R2 assumes byte ranges, which means a part can end mid-line and only part 01 has the header. The other option is that every part has the header line and only whole lines. This open point blocks acceptance.
3. For a split export, should the run also write a checksum of the whole export, `<export name>.sha256`? ADR-0023 doesn't require one. If you want it, I'll add a rule. PR #152's ADR-0024 R1 would then need a narrower exception.
