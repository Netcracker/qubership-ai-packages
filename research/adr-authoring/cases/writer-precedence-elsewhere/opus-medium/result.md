## Request 1

### File: docs/adr/0023-split-exports-larger-than-2-gib.md

````markdown
# Split an export larger than 2 GiB into part files of at most 2 GiB

## Status

Proposed

### Owner

@integration-lead

### Participants and approvers

- Integration lead, @integration-lead: approves the rules.

### Related ADRs

- [ADR-0021: Write one export file per partner and run, unless ADR-0023 splits the export](0021-one-export-file-per-run.md)
- [ADR-0022: Upload every export file to the partner's inbound directory](0022-upload-to-the-inbound-directory.md)
- [example/partner-contracts ADR-0007: Deliver one file per partner and night](https://github.com/example/partner-contracts/blob/main/docs/adr/0007-one-file-per-night.md)

## Context

Some partners' SFTP servers reject any file larger than 2 GiB (2147483648 bytes). For those partners, an export file
above that size never arrives. ADR-0021 R2 sets how many export files a run writes for each partner.

## Decision

We will write an export larger than 2 GiB as numbered part files of at most 2 GiB, each with its own checksum file, and
upload the part files in place of the export file.

### Terms

- **export**: the content that ADR-0021 has a run write into the export file of one partner and run, header line
  included.
- **export name**: the file name that the naming rule of ADR-0021 R1 gives the export file of a partner and run.
- **part file**: a file that R1 has a run write for an export.
- **part name**: the file name of a part file, as R3 gives it.
- **part checksum file**: a file that R5 has a run write for one part file.

### Rules

#### Part files

- **R1** (`export`). A run writes an export larger than 2 GiB (2147483648 bytes) as part files and writes no export file
  for that partner and run.
- **R2** (`export`). Each part file holds at most 2147483648 bytes.
- **R3** (`export`). The part files of an export are named `<export name>.partNN`, where `NN` numbers the part files
  from `01` up without gaps, written with at least two digits and zero-padded.
- **R4** (`export`). Joining the part files of an export in the order of their numbers gives the export, byte for byte.

#### Checksums

- **R5** (`export`). For each part file, a run writes a part checksum file named `<part name>.sha256` that holds the
  SHA-256 of that part file.

#### Upload

- **R6** (`upload`). Every part file is uploaded to the directory on the partner's SFTP server that ADR-0022 R1 uploads
  an export file to.
- **R7** (`upload`). Every part checksum file is uploaded to the directory on the partner's SFTP server that ADR-0022 R1
  uploads an export file to.

### Implementation notes

Adds no requirement. Write the export as a stream, and start a new part file each time the current one reaches
2147483648 bytes. Compute the SHA-256 of each part file while writing it, so that the run reads no part file a second
time.

### Justification

A partner whose SFTP server caps a file at 2 GiB can take every file of a split export (R1, R2). The part names keep
the export name, so a partner can tell which export a part file belongs to, and they sort in the order the parts join
(R3). A partner rebuilds the export by concatenating the part files, for example with `cat`, and needs no CSV-aware
tool to do it (R4). A checksum per part file lets a partner check each part on its own, and ask for only the part that
fails the check (R5). A partner's load script finds the part files and their checksum files in the same directory as
any other export file (R6, R7).

### Alternatives considered

- **A1. Compress the export file, for example with gzip, and keep one file.** Rejected by R1: compression does not
  bound the size of the file, so a large enough export still goes over 2 GiB.
- **A2. Ask each partner to raise the file size cap of their SFTP server.** The cap is outside our control, and
  partners would have to make the change before their next large export arrives.

## Consequences

Negative:

- A partner whose load script picks up one file per night has to change it to join the part files of a split export
  before loading it (R1, R4).
- A partner with a split export receives more than one order file in a night. That conflicts with the delivery rule of
  example/partner-contracts ADR-0007 R3 until that record changes.
- A partner's load script can find some part files in the inbound directory before the run has uploaded the rest
  (R6).

Follow-ups:

- The partner-relations team replaces example/partner-contracts ADR-0007 R3, in a new record of that repository, with a
  rule that allows the part files of an export larger than 2 GiB.
- The partner-relations team tells each partner whose export can go over 2 GiB how to join the part files and check
  their checksums.

## Open points

- **O1.** How an export is cut into part files. Under consideration: (a) at any byte, so a part file can end in the
  middle of a line, and only the joined part files form a valid CSV file (R2 and R4 assume this); (b) at line
  boundaries only, with each part file a CSV file with its own header line, so that joining them repeats the header.
  The integration lead decides with the partners concerned. Affects R2 and R4.
- **O2.** Whether a run that writes part files also writes a checksum file for the whole export, named
  `<export name>.sha256`, in addition to the part checksum files of R5. Under consideration: no; yes. The integration
  lead decides. Affects R5.
- **O3.** R7 assumes that part checksum files are uploaded along with the part files. Under consideration: upload them
  (R7 as written); keep them on the job's side only, and remove R7. The integration lead decides. Affects R7.
````

### File: docs/adr/0021-one-export-file-per-run.md

````markdown
# Write one export file per partner and run, unless ADR-0023 splits the export

## Status

Proposed

### Owner

@integration-lead

### Participants and approvers

- Integration lead, @integration-lead: approves the rules.

### Related ADRs

- [example/partner-contracts ADR-0007: Deliver one file per partner and night](https://github.com/example/partner-contracts/blob/main/docs/adr/0007-one-file-per-night.md)
- [ADR-0023: Split an export larger than 2 GiB into part files of at most 2 GiB](0023-split-exports-larger-than-2-gib.md)

## Context

Partners load the export into their own systems with a script that picks up one file per night.

## Decision

We will write all orders of a partner and run into one export file, except for an export that ADR-0023 R1 splits into
part files.

### Rules

#### Export files

- **R1** (`export`). The export file of a partner and run is named `<partner id>-<run date>.csv`.
- **R2** (`export`). Each run writes exactly one export file per partner, whatever its size, except where ADR-0023 R1
  has the run write part files instead. This exception holds only while ADR-0023 R1 binds a change.
- **R3** (`export`). A run for a partner with no orders writes an export file with the header line only.

### Justification

The partners' load scripts expect one file (R2), and an empty file tells them the run happened (R3).
````

### Message to the user

I added ADR-0023 (`docs/adr/0023-split-exports-larger-than-2-gib.md`) as `Proposed`. When an export is larger than 2 GiB, a run now writes it as part files of at most 2147483648 bytes each, named `<export name>.part01`, `.part02`, and so on. Each part file gets its own `<part name>.sha256`, and the part files are uploaded to the same directory as export files. In that case the run writes no single export file. R1 is the rule that takes precedence.

**ADR-0021 changes.** ADR-0021 is `Proposed` on this branch, so I added the exception to it directly:
- **R2:** now has an exception that points at ADR-0023 R1. The exception holds only while ADR-0023 R1 applies.
- **Title and Decision sentence:** both said "one export file" with no exception. That stopped being true, so I corrected them.
- **Related ADRs:** gained a link to ADR-0023.

R1 and R3 are unchanged, and I added no rule to ADR-0021. PR #140 adds R4 to the same file, so the R4 number belongs to it. Whichever of the two changes merges second will probably need a rebase, though the edits touch different lines.

**Contradictions this branch can't fix:**
- **ADR-0024 R1 (PR #152):** it requires exactly one checksum file per partner, `<export name>.sha256`. When ADR-0023 splits an export, that rule contradicts ADR-0023 R5 until it gets an exception. The exception would cover an export that ADR-0023 R1 splits, point at ADR-0023 R5, and hold only while ADR-0023 R5 applies. It can go into PR #152, or into a follow-up once both have merged.
- **example/partner-contracts ADR-0007 R3:** it says a partner gets exactly one order file per night. It's `Accepted` and owned by the partner-relations team. Until that team replaces it with a new record that allows part files, it contradicts ADR-0023 R1. I added this as a follow-up in ADR-0023.

ADR-0022 needed no change. A split run writes no export file, so ADR-0022 R1 has nothing extra to upload. Its `.tmp`-and-rename rule (R2) applies to part files as well.

**Questions:**
1. Should @integration-lead own ADR-0023, and should the partner-relations team be listed as approvers, given that it affects their contract?
2. **O1:** Should part files be cut at any byte, so that joining them rebuilds the CSV? That's what R2 and R4 assume now. Or should they be cut at line boundaries, with each part a CSV file that has its own header line?
3. **O2:** Should a split run also write a checksum file for the whole export, in addition to the per-part checksum files?
4. **O3:** Should part checksum files be uploaded along with the part files, as R7 assumes, or stay on the job's side?

ADR-0023 stays `Proposed` until O1–O3 are settled.
