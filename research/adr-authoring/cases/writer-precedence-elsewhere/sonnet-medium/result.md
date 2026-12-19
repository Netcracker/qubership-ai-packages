## Request 1

### File: docs/adr/0023-split-an-export-larger-than-2-gib-into-parts.md

````markdown
# Split an export larger than 2 GiB into parts of at most 2 GiB

## Status

Proposed

### Owner

<owner account>

### Participants and approvers

- <role>, <account>: approves the rules.

### Related ADRs

- [ADR-0021: Write one export file per partner and run unless the export is split](0021-one-export-file-per-run.md)
- [example/partner-contracts ADR-0007: Deliver one file per partner and night](https://github.com/example/partner-contracts/blob/main/docs/adr/0007-one-file-per-night.md)

## Context

The SFTP servers of some partners cap a file at 2 GiB (2147483648 bytes). An export file larger than that cannot be
uploaded to those servers, so those partners cannot take the export of a large run.

## Decision

We will split an export larger than 2 GiB into parts of at most 2 GiB, and give each part its own checksum file.

### Terms

- **export**: all orders of a partner and run, as the CSV content that one export file would hold.
- **export size**: the size in bytes of an export written as one file.
- **2 GiB**: 2147483648 bytes.
- **export name**: the file name that the naming rule of ADR-0021 gives the export file of a partner and run.
- **part**: one of the files that an export larger than 2 GiB is written as.
- **part name**: the name that R3 gives a part.

### Rules

#### Parts

- **R1** (`export`). A run writes an export whose export size is larger than 2 GiB as parts, and writes no single file
  for that export.
- **R2** (`export`). Each part is at most 2 GiB.
- **R3** (`export`). The parts of an export are named `<export name>.part01`, `<export name>.part02`, and so on. The
  number has two digits, starts at `01`, and follows the order of the content of the parts.

#### Checksum files

- **R4** (`export`). Each part has its own checksum file, named `<part name>.sha256`, that holds the SHA-256 of that
  part.

#### Upload

- **R5** (`upload`). Each part and the checksum file of each part are uploaded to `/inbound` on the partner's SFTP
  server.

### Justification

A part of at most 2 GiB fits under the cap of those servers (R1, R2). Part names that extend the export name keep the
parts of one export together and in order (R3). A checksum file per part lets a partner verify each part after the
transfer (R4). The parts and their checksum files have to reach the partner for the partner to take the export (R5).

## Consequences

Negative:

- A partner whose load script picks up one file per night receives several files for an export larger than 2 GiB
  (R1). The rule applies to every partner, including partners whose servers have no cap, because the sources name no way
  to tell the two apart.
- The one-file-per-night rule of example/partner-contracts ADR-0007 contradicts R1 for such an export until that
  repository gives its rule an exception or a replacement.

Follow-ups:

- Give the one-file-per-night rule of example/partner-contracts ADR-0007 an exception that points at R1 of this record,
  or replace it, once this record is accepted. The partner-relations team owns that repository.

## Open points

- **O1.** Are the checksum files of R4 uploaded to the partner? This record assumes they are, in the same directory as
  the parts (R5). The other answer is that the checksum files stay on the exporting side. The integration lead decides.
  It affects R5.
- **O2.** Where does a part end? The answers are at any byte, so that the parts joined in order give the export, or at
  the end of a row, with or without the header line repeated in each part. The integration lead decides, with the
  partners. It affects R1, R2, and R3.
````

### File: docs/adr/0021-one-export-file-per-run.md

````markdown
# Write one export file per partner and run unless the export is split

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

We will write all orders of a partner and run into one export file, except where an export is split as R1 of ADR-0023
says.

### Rules

#### Export files

- **R1** (`export`). The export file of a partner and run is named `<partner id>-<run date>.csv`.
- **R2** (`export`). Each run writes exactly one export file per partner, whatever its size, except for an export that
  R1 of ADR-0023 splits into parts. This exception holds only while R1 of ADR-0023 binds the change.
- **R3** (`export`). A run for a partner with no orders writes an export file with the header line only.

### Justification

The partners' load scripts expect one file (R2), and an empty file tells them the run happened (R3).
````

### Message to the user

I added `docs/adr/0023-split-an-export-larger-than-2-gib-into-parts.md` as `Proposed`. It has five rules:

- R1 to R3 cover the split: the trigger, the 2 GiB limit per part, and the `.part01`, `.part02` names.
- R4 gives each part a `<part name>.sha256` file.
- R5 uploads the parts and their checksum files to `/inbound`.

**I also edited `docs/adr/0021-one-export-file-per-run.md`.** Both records are `Proposed` on this branch, so the exception goes into the losing rule, not into a replacement.
- R2 now carries the exception for a split export. The exception holds only while ADR-0023 R1 binds the change.
- I changed the title and the Decision sentence, which the exception made false, and added ADR-0023 under Related ADRs.
- Pull request #140 also edits this file, adding R4 and probably touching the same lines near R2 and R3. Expect a merge conflict when the second one lands.
- If #140 merges, a split in the middle of a multibyte UTF-8 character would break its R4. That bears on O2 below.

**Rules in other changes that contradict this record.** I did not edit them.
- **Pull request #152:** its ADR-0024 R1 requires exactly one checksum file per partner, `<export name>.sha256`. That contradicts ADR-0023 R4 for a split export. I assumed ADR-0023 R4 wins. If so, #152 needs an exception in R1 that points at ADR-0023 R4. Please confirm which rule wins.
- **`example/partner-contracts`:** its accepted ADR-0007 R3 says a partner receives exactly one order file per night. That contradicts ADR-0023 R1 until the partner-relations team gives it an exception or a replacement. I recorded this under Consequences and Follow-ups. ADR-0023 should not be accepted before that team agrees.

**Questions I need answered:**
1. Who is the owner and who are the approvers? The records here carry those fields, and your request names no one. I left `<owner account>`, `<role>`, and `<account>` as visible placeholders.
2. Are the checksum files uploaded to the partner? I assumed yes (O1).
3. Does a part end at any byte, or at the end of a row, and is the header repeated in each part? I left this open (O2).
4. Does `<export name>` include `.csv`? I assumed it does, so a part is named `<partner id>-<run date>.csv.part01`.

**Two choices you may want to change.** An export of exactly 2 GiB stays one file. R1 applies to every partner, because the request gives no way to tell capped servers from the rest.

This change touches only `docs/adr/`, so it carries no `Implements` or `Defers` trailers.
