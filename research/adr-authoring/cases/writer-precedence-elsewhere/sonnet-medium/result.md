## Request 1

### File: docs/adr/0023-split-a-large-export-into-parts.md

````markdown
# Split an export larger than 2 GiB into parts with their own checksum files

## Status

Proposed

### Owner

@integration-lead

### Participants and approvers

- Integration lead, @integration-lead: approves the rules.

### Related ADRs

- [ADR-0021: Write one export file per partner and run, and split only a large one](0021-one-export-file-per-run.md)
- [ADR-0022: Upload every export file to the partner's inbound directory](0022-upload-to-the-inbound-directory.md)
- [example/partner-contracts ADR-0007: Deliver one file per partner and night](https://github.com/example/partner-contracts/blob/main/docs/adr/0007-one-file-per-night.md)

## Context

Some partners' SFTP servers cap a file at 2 GiB (2147483648 bytes), so those partners cannot take a larger export file.
The partners' load scripts pick up one file per night.

### Goals

- **G1**. Deliver an export of any size to a partner whose SFTP server caps the size of a file.

## Decision

We will split an export larger than 2 GiB (2147483648 bytes) into parts of at most that size, and give each part its
own checksum file.

### Terms

- **export**: the CSV content of one partner and run, with its header line and all its order lines.
- **export name**: the file name that [ADR-0021 R1](0021-one-export-file-per-run.md) gives the export of a partner and
  run.
- **part**: an export file that holds a contiguous piece of a split export.

### Rules

#### Parts

- **R1** (`export`). A run whose export for a partner is larger than 2 GiB (2147483648 bytes) writes that export as
  parts of at most 2 GiB (2147483648 bytes) each, and writes no file that holds the whole export.
- **R2** (`export`). The parts of an export are named `<export name>.part01`, `<export name>.part02`, and so on, in the
  order of their content.
- **R3** (`export`). Each part of an export ends at the end of a CSV record, and the parts joined in number order are
  byte for byte the export.

#### Checksum files

- **R4** (`export`). Each part has its own checksum file, `<part name>.sha256`, which holds the SHA-256 of that part.
- **R5** (`upload`). The checksum file of each part is uploaded to `/inbound` on the partner's SFTP server.

### Implementation notes

Adds no requirement. Count the bytes while writing, and start the next part before a record would take the current part
past the limit. Compute the SHA-256 of each part as it is written.

### Justification

Parts of at most 2 GiB fit under the cap of the partners' SFTP servers (R1, G1). Numbered names give the order in which
to join the parts (R2, R3). Ending each part at the end of a record keeps a record, and each of its characters, in one
file (R3). A checksum file per part lets a partner verify each file as it arrives (R4).

A part is an export file, so [ADR-0022 R1](0022-upload-to-the-inbound-directory.md), on where export files are
uploaded, covers the parts. A checksum file is not an export file, so R5 covers it.

### Alternatives considered

- **A1. Write one export file whatever its size.** This was the earlier answer in ADR-0021. A partner whose SFTP server
  caps a file at 2 GiB cannot take a larger export (G1). Rejected by R1.

## Consequences

Negative:

- A partner's load script has to pick up several files and join them for a large export (R1).
- Only the first part starts with the header line, so a script cannot load each part as a separate CSV file (R3).
- The part names do not give the number of parts, so a script cannot tell from the names whether all parts have arrived
  (R2).
- A large export is split even for a partner whose SFTP server has no cap (R1).

Follow-ups:

- The partner-relations team replaces example/partner-contracts ADR-0007 R3, on the number of order files a partner
  receives per night, in a new record.
- Partners who can receive a split export adapt their load scripts to parts.

## Open points

- **O1.** May a part end in the middle of a CSV record? R3 assumes that it may not. The other answer is to cut at any
  byte, which fills each part but can split a record or a UTF-8 character. @integration-lead decides. Affects R3.
- **O2.** Do partners receive the checksum files of the parts in `/inbound`? R5 assumes that they do. The other answers
  are another directory, or no upload. @integration-lead decides. Affects R5.
````

### File: docs/adr/0021-one-export-file-per-run.md

````markdown
# Write one export file per partner and run, and split only a large one

## Status

Proposed

### Owner

@integration-lead

### Participants and approvers

- Integration lead, @integration-lead: approves the rules.

### Related ADRs

- [example/partner-contracts ADR-0007: Deliver one file per partner and night](https://github.com/example/partner-contracts/blob/main/docs/adr/0007-one-file-per-night.md)
- [ADR-0023: Split an export larger than 2 GiB into parts with their own checksum files](0023-split-a-large-export-into-parts.md)

## Context

Partners load the export into their own systems with a script that picks up one file per night.

## Decision

We will write all orders of a partner and run into one export file, except where
[ADR-0023 R1](0023-split-a-large-export-into-parts.md), on splitting a large export, applies.

### Rules

#### Export files

- **R1** (`export`). The export file of a partner and run is named `<partner id>-<run date>.csv`, except that a part of
  a split export is named as [ADR-0023 R2](0023-split-a-large-export-into-parts.md), on part names, requires. This
  exception holds only while ADR-0023 R2 binds the change.
- **R2** (`export`). Each run writes exactly one export file per partner, whatever its size, except where
  [ADR-0023 R1](0023-split-a-large-export-into-parts.md), on splitting a large export, applies. This exception holds
  only while ADR-0023 R1 binds the change.
- **R3** (`export`). A run for a partner with no orders writes an export file with the header line only.

### Justification

The partners' load scripts expect one file (R2), and an empty file tells them the run happened (R3).
````

### Message to the user

I added ADR-0023 as `Proposed`. To let it win over the one-file rule, I edited ADR-0021: the title, the Decision sentence, **Related ADRs**, an exception in ADR-0021 R2, and one in ADR-0021 R1 for part names. ADR-0022 is unchanged.

**Conflicts I couldn't fix from this branch**

- **Partner contract:** example/partner-contracts ADR-0007 R3 (`Accepted`) requires exactly one order file per night, so splitting contradicts it. The partner-relations team needs to replace that rule in a new record. Please raise this with them before any code ships, because partners' load scripts that expect one file may fail on parts.
- **PR #152:** ADR-0024 R1 requires one checksum file per partner and run, which contradicts ADR-0023 R4. ADR-0024 R1 needs an exception such as: "except for a split export, where ADR-0023 R4 applies. This exception holds only while ADR-0023 R4 binds the change."
- **PR #140:** it also edits ADR-0021, so check the merge. Its UTF-8 rule would apply to each part, and cutting at the end of a record (ADR-0023 R3) keeps each part valid UTF-8.

**Please confirm**

- **Where parts are cut:** I assumed only at the end of a CSV record (ADR-0023 O1).
- **Checksum upload:** I assumed the checksum files go to `/inbound` too (ADR-0023 O2).
- **Owner and approver:** I copied @integration-lead from the other records. Is that right for this one?
- **Exact cap:** I read 2 GiB as 2147483648 bytes. Some servers stop one byte earlier, at 2147483647, so check the partners' actual limit.
