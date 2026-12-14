## Request 1

### File: docs/adr/0023-split-an-export-larger-than-2-gib.md

````markdown
# Split an export larger than 2 GiB into parts of at most 2 GiB

## Status

Proposed

### Owner

@integration-lead

### Participants and approvers

- Integration lead, @integration-lead: approves the rules.

### Related ADRs

- [ADR-0021: Write one export file per partner and run](0021-one-export-file-per-run.md): R1 here applies instead of
  ADR-0021 R2 to an export larger than the size limit. ADR-0021 R1 names the export file that R3 here builds on.
- [ADR-0022: Upload every export file to the partner's inbound directory](0022-upload-to-the-inbound-directory.md):
  R6 here applies ADR-0022 R1 and R2 to each part.
- [example/partner-contracts ADR-0007: Deliver one file per partner and night](https://github.com/example/partner-contracts/blob/main/docs/adr/0007-one-file-per-night.md):
  its R3 requires exactly one order file per night. This record does not change it (O1).

## Context

The SFTP servers of some partners cap a file at 2 GiB (2147483648 bytes). ADR-0021 R2 writes one export file per
partner and run, whatever its size, so these partners cannot take an export larger than the cap.

## Decision

We will split an export larger than 2 GiB (2147483648 bytes) into numbered parts of at most 2 GiB each, and write one
SHA-256 checksum file for each part.

### Terms

- **size limit**: 2 GiB, which is 2147483648 bytes.
- **export**: the content that ADR-0021 R1 and R3 have a run write for one partner, counted as the bytes it would have
  as one file, header line included.
- **export name**: the name that ADR-0021 R1 gives the export file of a partner and run, `<partner id>-<run date>.csv`.
- **part**: one of the files that R1 has the run write in place of the export file.
- **part name**: the export name followed by `.part` and the two-digit number of the part, as R3 states.

### Rules

#### Splitting

- **R1** (`export`). Where the export of a partner and run is larger than the size limit, the run writes it as parts
  and writes no file under the export name. This rule applies instead of ADR-0021 R2 to that export.
- **R2** (`export`). Each part is at most the size limit.
- **R3** (`export`). The parts are named `<export name>.part01`, `<export name>.part02`, and so on, numbered from 01
  in steps of one, and the parts concatenated in number order hold the bytes of the export in their original order.
- **R4** (`export`). Each part ends at the end of a line of the export.

#### Checksums

- **R5** (`export`). For each part, the run writes one checksum file named `<part name>.sha256`, holding the SHA-256
  of that part.

#### Upload

- **R6** (`upload`). ADR-0022 R1 and R2 apply to each part as they apply to an export file.

### Justification

A partner whose SFTP server caps a file at 2 GiB can take each part (R1, R2). Concatenating the parts in number order
restores the export, and a part that ends at a line boundary can be loaded or inspected without a broken row (R3, R4).
A checksum file for each part lets a partner verify a part as soon as it arrives, without waiting for the rest (R5).
Uploading the parts the way ADR-0022 uploads an export file keeps the temporary name and rename that protect the
partner's load script (R6).

## Consequences

Negative:

- A partner whose load script picks up one file per night must handle parts when its export exceeds the size limit
  (R1).
- A split export delivers several files in one night, which ADR-0007 R3 of `example/partner-contracts` does not allow
  until its owners decide O1.

Follow-ups:

- When this record is accepted, add a line under **Related ADRs** of ADR-0021 that names R2 as replaced for an export
  larger than the size limit.
- Ask the partner-relations team to decide O1.

## Open points

- **O1.** ADR-0007 R3 of `example/partner-contracts` is `Accepted` and reads: "A partner receives exactly one order
  file per night." A split export is several files. Answers under consideration: the partner-relations team amends or
  supersedes ADR-0007 R3 to allow parts, or it rules that the parts of one export count as one order file. The
  partner-relations team decides. It affects R1 and R3.
- **O2.** Pull request #152 proposes ADR-0024, whose R1 has each run write exactly one checksum file per partner,
  `<export name>.sha256`. R5 writes no such file for a split export. Answers under consideration: ADR-0024 R1 excludes
  a split export, or a split export also gets `<export name>.sha256` over the concatenated parts. The owners of both
  records decide, and the record that merges second carries the change. It affects R5.
- **O3.** R4 assumes that a part ends at a line boundary, and R3 assumes that only the first part holds the header
  line. Answers under consideration for the header: only the first part holds it, or every part repeats it. A repeated
  header breaks the concatenation in R3. The integration lead decides, with the affected partners. It affects R3
  and R4.
- **O4.** R3 numbers parts with two digits, which allows 99 parts. Answers under consideration: use three digits where
  an export needs more than 99 parts, or stop the run with an error. The integration lead decides. It affects R3.
- **O5.** ADR-0022 does not cover checksum files. Answers under consideration: upload each `<part name>.sha256` to
  `/inbound` beside its part, or leave the checksum files on the exporting side. The integration lead decides. It
  affects R5 and R6.
````

### Message to the user

I added ADR-0023 as `Proposed`. I changed no other file. I did not edit ADR-0021, so it won't conflict with #140, and ADR-0022 and the `README.md` are unchanged. The record states that its R1 applies instead of ADR-0021 R2 for an export over 2 GiB. After ADR-0023 is accepted, ADR-0021 gains a line under **Related ADRs** that names R2 as replaced. Please do that after #140 merges.

Please decide or confirm these:

1. **Owner.** I used `@integration-lead`, as in ADR-0021 and ADR-0022. Is that right?
2. **ADR-0007 R3 in `example/partner-contracts`.** It is `Accepted` and says a partner gets exactly one order file per night. A split export breaks it, and this record can't change it. The partner-relations team has to amend or supersede it, or rule that parts count as one file (O1).
3. **PR #152 (ADR-0024 R1).** It requires one `<export name>.sha256` per run, which conflicts with a checksum per part. Which record carries the exception (O2)?
4. **Row boundaries and header.** I assumed a part ends at a line boundary, and that only the first part holds the header line, so concatenating the parts restores the export. Is that right (O3)?
5. **Numbering.** Two digits allow 99 parts. What should happen beyond that (O4)?
6. **Checksum upload.** Should each `.sha256` file go to `/inbound` beside its part (O5)?
7. **Export name.** I took `<export name>` to be the full ADR-0021 R1 name, so a part is `<partner id>-<run date>.csv.part01`. Confirm that.

The record is `Proposed`, and the guide's default means it binds no change yet. When the code lands, end the commit message and the pull request description with `Implements: ADR-0023 R1, R2, R3, R4, R5, R6`, or with a `Defers` line for any rule you leave out. I left out **Alternatives considered** because you named none.
