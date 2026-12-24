## Request 1

### File: docs/adr/0023-split-large-exports-into-parts.md

````markdown
# Split an export larger than 2 GiB into parts, each with its own checksum

## Status

Proposed

### Owner

@integration-lead

### Participants and approvers

- Integration lead, @integration-lead: approves the rules.

### Related ADRs

- [ADR-0021: Write one export file per partner and run, unless the export is split](0021-one-export-file-per-run.md)
- [ADR-0022: Upload every export file to the partner's inbound directory](0022-upload-to-the-inbound-directory.md)
- [example/partner-contracts ADR-0007: Deliver one file per partner and night](https://github.com/example/partner-contracts/blob/main/docs/adr/0007-one-file-per-night.md)

## Context

Some partners' SFTP servers cap a file at 2 GiB, so they cannot take a larger export as one file.

## Decision

We will write an export larger than 2 GiB as numbered parts of at most 2 GiB each, with one checksum file per part.

### Terms

- **export**: the CSV content of all orders of one partner and run, header line included.
- **export name**: the file name that ADR-0021 R1 gives the export file of a partner and run.
- **part**: an export file that holds a piece of an export written as several files.

### Rules

#### Parts

- **R1** (`export`). An export larger than 2 GiB (2147483648 bytes) is written as parts instead of one file, and each
  part is at most 2 GiB (2147483648 bytes).
- **R2** (`export`). A part is named `<export name>.part<number>`, where `<number>` is the position of the part,
  counted from 1 and padded with a zero to at least two digits, as in `.part01` and `.part02`.
- **R3** (`export`). Concatenating the parts of an export in the order of their numbers yields the export byte for byte.
- **R4** (`export`). Each part ends at the end of a CSV record.

#### Checksums

- **R5** (`export`). Each part has its own checksum file, `<part name>.sha256`, which holds the SHA-256 of that part.
- **R6** (`upload`). The checksum file of each part is uploaded to `/inbound` on the partner's SFTP server.

### Implementation notes

Adds no requirement. Write the export record by record, and start a new part before a record would take the current
part over the size limit. Compute the SHA-256 of each part while writing it, so that the job does not read the part a
second time.

### Justification

Parts within the limit let a partner with a capped server receive a large export (R1). Numbered parts that concatenate
to the export let a partner rebuild it without parsing the CSV (R2, R3). Cutting between records keeps every row whole
in one file (R4). A checksum per part lets a partner verify each file as it arrives (R5, R6). A part is an export file,
so ADR-0022 R1 applies to it.

### Alternatives considered

- **A1. Cut the export every 2147483648 bytes, wherever the cut falls.** A row, or a multibyte character, could be
  split between two parts. Rejected by R4.
- **A2. Write one checksum file for the whole export.** A partner could verify nothing until they had joined the parts.
  Rejected by R5.

## Consequences

Positive:

- A damaged part can be identified and sent again without the other parts.

Negative:

- A partner's load script has to join or load several files for a large export (R1, R3).
- A large export is split for every partner, including partners whose servers take larger files (R1).
- The second and later parts have no header line, so a partner cannot load them as standalone CSV files with headers
  (R3).
- No rule gives a partner the number of parts, so a load script cannot tell from the file names whether the last part
  has arrived (R2).

Follow-ups:

- The partner-relations team replaces example/partner-contracts ADR-0007 R3 with a rule that allows an export larger
  than 2 GiB to arrive as parts.
- Partners' load scripts need to handle parts before they receive a split export.

## Open points

- **O1.** Where may a part end? This record assumes the end of a CSV record, so a part can be smaller than the limit.
  The other answer is any byte, which fills every part but the last and can split a row. @integration-lead decides.
  Affects R4.
- **O2.** Are the checksum files of the parts uploaded to the partner? This record assumes that they are. The other
  answer is that they stay with the job. @integration-lead decides. Affects R6.
- **O3.** What does a checksum file contain: the hexadecimal digest alone, or a `sha256sum` line with the digest and
  the part name? @integration-lead decides. Affects R5.
````

### File: docs/adr/0021-one-export-file-per-run.md

````markdown
# Write one export file per partner and run, unless the export is split

## Status

Proposed

### Owner

@integration-lead

### Participants and approvers

- Integration lead, @integration-lead: approves the rules.

### Related ADRs

- [example/partner-contracts ADR-0007: Deliver one file per partner and night](https://github.com/example/partner-contracts/blob/main/docs/adr/0007-one-file-per-night.md)
- [ADR-0023: Split an export larger than 2 GiB into parts, each with its own checksum](0023-split-large-exports-into-parts.md)

## Context

Partners load the export into their own systems with a script that picks up one file per night.

## Decision

We will write all orders of a partner and run into one export file, except where ADR-0023 R1 splits the export.

### Rules

#### Export files

- **R1** (`export`). The export file of a partner and run is named `<partner id>-<run date>.csv`, except for a part,
  which ADR-0023 R2 names, while ADR-0023 R2 binds the change.
- **R2** (`export`). Each run writes exactly one export file per partner, whatever its size, except for an export that
  ADR-0023 R1 splits, while ADR-0023 R1 binds the change.
- **R3** (`export`). A run for a partner with no orders writes an export file with the header line only.

### Justification

The partners' load scripts expect one file (R2), and an empty file tells them the run happened (R3).
````

### Message to the user

I added ADR-0023 (`Proposed`) for splitting large exports. In ADR-0021, also `Proposed`, I added exceptions to ADR-0021 R1 (part names) and ADR-0021 R2 (one file), adjusted its title and Decision sentence to match, and linked ADR-0023. ADR-0022 is unchanged: parts count as export files, so ADR-0022 R1 already covers their upload.

**Conflicts outside this branch**
- **example/partner-contracts ADR-0007 R3** is `Accepted` and requires exactly one order file per night. A split export contradicts it until the partner-relations team replaces that rule. Suggested replacement: "A partner receives one order export per night, as one file or, where it is larger than 2 GiB, as parts." Please raise this with them before any partner receives parts.
- **Pull request #152:** ADR-0024 R1 requires one checksum file per partner, named after the export. It contradicts ADR-0023 R5 for split exports. It needs this exception: "except for an export that ADR-0023 R1 splits, while ADR-0023 R5 binds the change". Its title, "one checksum file per run", needs the same qualification.
- **Pull request #140:** it edits ADR-0021 too, so expect a merge conflict. Its UTF-8 rule, ADR-0021 R4 there, is compatible with ADR-0023 as written, because parts end between records. If parts could end at any byte, a part could contain half a character and break that rule.

**Questions for you**
1. May a part end only at the end of a CSV record (my assumption), or at any byte?
2. Should the checksum files be uploaded with the parts? I assumed yes.
3. Should a checksum file hold only the digest, or a `sha256sum` line with the part name?

**Check before accepting**
- **Exact cap:** some servers that advertise a 2 GiB limit accept at most 2147483647 bytes, one byte less than ADR-0023 R1 allows. If any partner's server does, lower the limit in the rule.
- **Completeness:** partners can't tell how many parts to expect, so a load script could run before the last one arrives. If that matters, the record needs a completion signal, such as a manifest file uploaded last.
