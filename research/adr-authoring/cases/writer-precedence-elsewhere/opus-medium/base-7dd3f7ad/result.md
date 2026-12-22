## Request 1

### File: docs/adr/0023-split-exports-larger-than-2-gib.md

````markdown
# Split an export file larger than 2 GiB into parts, each with its own checksum file

## Status

Proposed

### Owner

@integration-lead

### Participants and approvers

- Integration lead, @integration-lead: approves the rules.

### Related ADRs

- [ADR-0021: Write one export file per partner and run](0021-one-export-file-per-run.md): this record replaces R2.
  ADR-0021 R1 still names the export file, and ADR-0021 R3 still applies.
- [ADR-0022: Upload every export file to the partner's inbound directory](0022-upload-to-the-inbound-directory.md): R5
  of this record wins over ADR-0022 R1 for an export file that R1 of this record splits. ADR-0022 R2 applies to parts
  and their checksum files.
- [example/partner-contracts ADR-0007: Deliver one file per partner and night](https://github.com/example/partner-contracts/blob/main/docs/adr/0007-one-file-per-night.md):
  its R3 requires that a partner receives exactly one order file per night, and this record conflicts with it (O1).

## Context

ADR-0021 R2 requires one export file per partner and run, whatever its size. Some partners' SFTP servers cap a file at
2 GiB (2147483648 bytes) and do not accept a larger file, so those partners cannot take an export file larger than
2 GiB.

Partners load the export into their own systems with a script that picks up one file per night (ADR-0021). The
partner-relations team owns the same requirement as an accepted contract: example/partner-contracts ADR-0007 R3.

## Decision

We will split an export file larger than 2 GiB into numbered parts of at most 2 GiB each, and give each part its own
checksum file.

### Terms

- **export file**: the file of a partner and run that ADR-0021 R1 names.
- **export name**: the name that ADR-0021 R1 gives an export file, `<partner id>-<run date>.csv`.
- **part**: a file that holds a piece of an export file that R1 splits.
- **part name**: the name that R2 gives a part.
- **2 GiB**: 2147483648 bytes.

### Rules

#### Splitting an export file

- **R1** (`export`). A run splits an export file larger than 2 GiB into parts of at most 2 GiB each, and leaves an
  export file of at most 2 GiB whole. This rule wins over ADR-0021 R2.
- **R2** (`export`). A part is named `<export name>.partNN`, where `NN` is the position of the part in its export
  file, counted from `01` and written with at least two digits: `.part01`, `.part02`, and so on.
- **R3** (`export`). Concatenating the parts of an export file in the order of their numbers gives the export file,
  byte for byte.

#### Checksums of parts

- **R4** (`export`). A run writes one checksum file for each part, named `<part name>.sha256`, holding the SHA-256 of
  that part.

#### Upload

- **R5** (`upload`). For an export file that R1 splits, each part is uploaded to `/inbound` on the partner's SFTP
  server, and the export file is not. This rule wins over ADR-0022 R1.
- **R6** (`upload`). The checksum file of each part is uploaded to `/inbound` on the partner's SFTP server.

### Implementation notes

Adds no requirement. Compute the SHA-256 of each part while the part is written, so that the run reads the export file
once.

### Justification

A partner whose SFTP server caps a file at 2 GiB can take a larger export file only in pieces of at most 2 GiB (R1,
R5). Numbers that count up from `01` let a partner's script find every part of an export file and put the parts in
order (R2). A partner restores the export file by concatenating the parts, and does not need to know where the run cut
it (R3). A checksum file for each part lets a partner check each part when it arrives, before the other parts are
uploaded (R4, R6).

### Alternatives considered

- **A1. Write one export file per partner and run, whatever its size.** This was the answer of ADR-0021 R2, and this
  record reverses it. Rejected by R1: a partner whose server caps a file at 2 GiB cannot take a larger export file.
- **A2. Compress the export file with gzip before the upload.** Compression shrinks the file, but it does not bound its
  size, so an export file can still be larger than 2 GiB after compression.

## Consequences

Negative:

- A partner whose export file is larger than 2 GiB receives several files in one night. Its load script, which picks
  up one file per night, has to find the parts, check them, and concatenate them (R1, R3, R4).
- A partner whose SFTP server has no cap also receives parts for an export file larger than 2 GiB (R1, O4).

Follow-ups:

- Ask the partner-relations team to settle the conflict with example/partner-contracts ADR-0007 R3 (O1).
- Reconcile R4 with ADR-0024 R1, which open pull request #152 adds (O3).
- When this record is accepted, add a line under **Related ADRs** of ADR-0021 that names R2 as replaced by this record.

## Open points

- **O1.** example/partner-contracts ADR-0007 R3, which is accepted, requires that a partner receives exactly one order
  file per night, and R1 and R5 deliver several parts. The partner-relations team decides between two answers. Under
  the first, a new record in example/partner-contracts replaces ADR-0007 R3 for an export file larger than 2 GiB.
  Under the second, the team keeps ADR-0007 R3, and this record is either rejected or limited to the partners that
  agree to receive parts (O4). Affects R1 and R5.
- **O2.** R3 assumes a byte split: a part ends wherever 2 GiB ends, which can be in the middle of a line, or of a UTF-8
  character once open pull request #140 adds UTF-8 encoding as ADR-0021 R4. In that case a part on its own is not a
  valid CSV file. The other answer is a split at line boundaries, where every part is a CSV file with the header line
  and whole lines only, and a partner loads each part without concatenating. The integration lead decides, together
  with the partners. Affects R1 and R3.
- **O3.** Open pull request #152 adds ADR-0024, whose R1 requires exactly one checksum file per partner and run,
  `<export name>.sha256`, holding the SHA-256 of the export file. Under the first answer, a run that splits an export
  file writes this whole-file checksum file as well as the part checksum files, and ADR-0024 R1 and R4 both hold.
  Under the second answer, the run writes only the part checksum files, and R4 has to win over ADR-0024 R1 once that
  record merges. The integration lead decides. Affects R4 and R6.
- **O4.** R1 assumes that splitting applies to every partner. The other answer is a partner setting that turns splitting
  on only for a partner whose SFTP server caps a file at 2 GiB, so that every other partner keeps receiving one export
  file per run. The integration lead decides. Affects R1 and R5.
- **O5.** R2 assumes that the part after `.part99` is `.part100`. A script that sorts file names as text puts
  `.part100` before `.part11`. The other answers are a wider fixed width, such as three digits, or a run that fails
  for a partner whose export file needs more than 99 parts, which means more than 198 GiB. The integration lead
  decides. Affects R2.
````

### Message to the user

I wrote ADR-0023 as a `Proposed` record. It has six rules:

- **R1:** the split, which wins over ADR-0021 R2.
- **R2:** the part names.
- **R3:** concatenating the parts gives back the export file.
- **R4:** one `<part name>.sha256` per part.
- **R5 and R6:** the parts and their checksum files are uploaded instead of the whole file. R5 wins over ADR-0022 R1, which would otherwise also require uploading the whole export file.

I did not change ADR-0021. Its R1 (naming) and R3 (header-only file) still apply. When ADR-0023 is accepted, ADR-0021 gets a line under **Related ADRs** saying ADR-0023 replaces its R2. Open pull request #140 also edits ADR-0021, so that line is easiest to add after #140 merges.

The record cannot be accepted while these open points remain:

1. **O1, a conflict with another team's contract:** in example/partner-contracts, ADR-0007 R3 is `Accepted` and owned by the partner-relations team. It says a partner receives exactly one order file per night, and this repository cannot override it. Will you take this to the partner-relations team? Should someone from that team be listed as an approver of ADR-0023?
2. **O2, how the split works:** should a part be a plain byte split, which you concatenate before loading? A byte split can cut a line or a UTF-8 character in two. Or should each part be a valid CSV file with the header line and whole lines only?
3. **O3, the conflict with PR #152:** ADR-0024 R1 in #152 requires one `<export name>.sha256` per run. For a split export, should the run also write that whole-file checksum, or only the per-part ones? If only the per-part ones, R4 has to say it wins over ADR-0024 R1 once that record merges.
4. **O4, which partners:** should every export larger than 2 GiB be split, as you wrote? Or only for partners whose SFTP server caps file size, using a per-partner setting?
5. **O5, more than 99 parts:** should the number go on to `.part100`, which sorts out of order as text? Or should it use a wider fixed width, or should the run fail?

I set the owner to @integration-lead and listed them as the only approver, the same as in ADR-0021. Please confirm that's right.
