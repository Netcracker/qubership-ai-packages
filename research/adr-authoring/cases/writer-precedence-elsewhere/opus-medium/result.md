## Request 1

### File: docs/adr/0023-split-exports-larger-than-2-gib.md

````markdown
# Split an export larger than 2 GiB into parts of at most 2 GiB, each with its own checksum file

## Status

Proposed

### Owner

@integration-lead

### Participants and approvers

- Integration lead, @integration-lead: approves the rules.

### Related ADRs

- [ADR-0021: Write one export file per partner and run unless the export is split into parts](0021-one-export-file-per-run.md)
- [example/partner-contracts ADR-0007: Deliver one file per partner and night](https://github.com/example/partner-contracts/blob/main/docs/adr/0007-one-file-per-night.md)

## Context

The job writes each partner's orders once a night and uploads them to the partner's SFTP server. Some partners' SFTP
servers refuse a file larger than 2 GiB (2147483648 bytes). A partner with many orders in one night can get an export
above that size, and such a partner cannot take it.

## Decision

We will split an export larger than 2 GiB into numbered parts of at most 2 GiB, and write a checksum file for each part.

### Terms

- **export**: the orders of one partner and run as the run writes them, header line included.
- **size of an export**: the number of bytes the export takes when written as one file.
- **export name**: the file name that ADR-0021 R1 sets for the export file of a partner and run, read without its
  exception for split exports.
- **part**: a file that R1 writes for an export that R1 splits.
- **part name**: the file name of a part, as R1 sets it.

### Rules

#### Parts

- **R1** (`export`). An export whose size is larger than 2147483648 bytes (2 GiB) is written as parts, and the run
  writes no file named with the export name alone for it. Each part is at most 2147483648 bytes and is named
  `<export name>.partNN`, where `NN` is the part's two-digit sequence number, starting at `01`.
- **R2** (`export`). Concatenating the parts of an export in sequence order gives the export byte for byte, and each
  part ends at the end of a CSV line.

#### Checksums

- **R3** (`export`). For each part, the run writes a checksum file named `<part name>.sha256` that holds the SHA-256 of
  that part.

### Implementation notes

Adds no requirement. Write the export through a writer that starts the next part before a line that would take the
current part past 2147483648 bytes. Compute the SHA-256 of each part while writing it, so that no part is read a second
time.

### Justification

A partner whose SFTP server caps a file at 2 GiB can take every part (R1). Because the parts keep the bytes in order and
break only between lines, a partner rebuilds the export by concatenating the parts, and no line is cut in two (R2). A
checksum for each part lets a partner check each part as it arrives and find which part broke in transfer (R3).

### Alternatives considered

- **A1. Compress the export file with gzip so that it fits under 2 GiB.** A large enough export still exceeds 2 GiB
  after compression, and the partners' load scripts read plain CSV.
- **A2. Split the export by order count.** An order count sets no bound in bytes, and the SFTP servers enforce their
  cap in bytes.
- **A3. Write one checksum file for the whole export.** A partner could check the transfer only after every part has
  arrived, and could not tell which part broke.

## Consequences

Negative:

- A partner whose load script picks up one file per night cannot load a split export until its script joins the parts
  (R1, R2).
- R1 splits an export larger than 2 GiB for every partner, including partners whose SFTP servers take larger files.

Follow-ups:

- Ask the partner-relations team to replace example/partner-contracts ADR-0007 R3, on the number of order files a
  partner receives per night, for a split export.

## Open points

- **O1.** R1 assumes that the partners' SFTP servers accept a file of exactly 2147483648 bytes. If a cap stops at
  2147483647 bytes, the largest part size in R1 changes to 2147483647. The integration lead decides with the partners.
  Affects R1.
- **O2.** R2 assumes that only the first part carries the header line, and that each part ends at the end of a CSV
  line. The answers under consideration: (a) as R2 states; (b) every part starts with the header line, so that each
  part loads on its own, and concatenation no longer gives the export byte for byte; (c) a part may end at any byte.
  The integration lead decides. Affects R2.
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
- [ADR-0023: Split an export larger than 2 GiB into parts of at most 2 GiB, each with its own checksum file](0023-split-exports-larger-than-2-gib.md)

## Context

Partners load the export into their own systems with a script that picks up one file per night.

## Decision

We will write all orders of a partner and run into one export file, unless ADR-0023 splits the export into parts.

### Rules

#### Export files

- **R1** (`export`). The export file of a partner and run is named `<partner id>-<run date>.csv`, except for an export
  that the size limit of ADR-0023 R1 splits into parts, while ADR-0023 binds a change.
- **R2** (`export`). Each run writes exactly one export file per partner, whatever its size, except for an export that
  the size limit of ADR-0023 R1 splits into parts, while ADR-0023 binds a change.
- **R3** (`export`). A run for a partner with no orders writes an export file with the header line only.

### Justification

The partners' load scripts expect one file (R2), and an empty file tells them the run happened (R3).
````

### Message to the user

I added ADR-0023 (`Proposed`) and gave ADR-0021 exceptions so that ADR-0023 R1 wins:

- **ADR-0021 R1** (the file name) and **ADR-0021 R2** (exactly one file) each have an exception for an export that ADR-0023 R1 splits. The exception applies only while ADR-0023 binds a change.
- **ADR-0021's title and Decision sentence** now say "unless the export is split into parts", because the exceptions made the old wording untrue.
- **ADR-0021's Related ADRs** now links ADR-0023.

PR #140 edits the same file. Its R4 (UTF-8) works with ADR-0023 R2 as written, because parts break only between lines. If O2 ends up as answer (c), split at any byte, a part could cut a multi-byte character, and R4 would need an exception. Whichever of the two PRs merges second needs a rebase.

These conflicts are outside this branch:

- **ADR-0024 R1 from PR #152**: "exactly one checksum file per partner, `<export name>.sha256`" contradicts ADR-0023 R3 for a split export. It needs an exception that points at ADR-0023 R3 and applies while ADR-0023 binds a change. Until it gets one, the two rules contradict each other. Should a split export also keep a checksum file for the whole export, or only one per part?
- **example/partner-contracts ADR-0007 R3** ("exactly one order file per night") is `Accepted`, so the partner-relations team has to replace it for split exports. Until they do, it contradicts ADR-0023 R1. I added this as a follow-up.

Questions:

1. **Owner and approver**: I used @integration-lead for both, the same as ADR-0021 and ADR-0022. Is that right?
2. **Upload**: ADR-0022 R1 uploads "every export file". Does that cover the parts and their checksum files? If you want that explicit, I'd edit ADR-0022 R1 to name parts as well.
3. **Scope**: R1 splits large exports for every partner, including partners whose servers take larger files. Is that what you want, or should splitting apply only to partners with a 2 GiB cap?
4. **O1 and O2** keep the record `Proposed`:
   - O1: is the cap 2147483648 or 2147483647 bytes?
   - O2: does the header line appear only in the first part or in every part, and should parts break at line ends?
5. **Checksum format**: the record says the checksum file "holds the SHA-256" but doesn't fix a format. I'd match whatever ADR-0024 settles in PR #152.

I wrote no rule for more than 99 parts, which would need an export of about 198 GiB. Tell me if that can happen.
