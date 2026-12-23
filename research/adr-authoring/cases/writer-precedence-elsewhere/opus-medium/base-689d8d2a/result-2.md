## Request 1

### File: docs/adr/0023-split-exports-larger-than-2-gib-into-parts.md

````markdown
# Split an export larger than 2 GiB into part files, each with its own checksum file

## Status

Proposed

### Owner

@integration-lead

### Participants and approvers

- Integration lead, @integration-lead: approves the rules.

### Related ADRs

- [ADR-0021: Write one export file per partner and run, except for an export that is split into part files](0021-one-export-file-per-run.md)
- [example/partner-contracts ADR-0007: Deliver one file per partner and night](https://github.com/example/partner-contracts/blob/main/docs/adr/0007-one-file-per-night.md)

## Context

Some partners' SFTP servers reject a file larger than 2 GiB (2147483648 bytes). Under the number of export files per
partner and run that ADR-0021 R2 sets, an export larger than that reaches these partners as one file, and their servers
reject it.

## Decision

We will write an export larger than 2 GiB as numbered part files of at most 2 GiB each, and give each part file its own
checksum file.

### Terms

- **export name**: the name that ADR-0021 R1 gives the export file of a partner and run, also where R1 has the run write
  no export file.
- **export content**: the bytes that the run would write into the export file of a partner and run under ADR-0021.
- **part file**: a file that the run writes in place of an export file, as R1 states.

### Rules

#### Part files

- **R1** (`export`). Where the export content of a partner and run is larger than 2 GiB (2147483648 bytes), the run
  writes no export file for that partner and writes the export content as part files instead, each at most 2 GiB
  (2147483648 bytes).
- **R2** (`export`). The part files of a partner and run, joined in the order of the numbers in their names, are byte
  for byte the export content.
- **R3** (`export`). The part files of a partner and run are named `<export name>.part01`, `<export name>.part02`, and
  so on: the number starts at `01`, rises by one for each part file, and has two digits.

#### Checksums

- **R4** (`export`). For each part file, the run writes a checksum file named `<part file name>.sha256` that holds the
  SHA-256 of that part file.

#### Upload

- **R5** (`upload`). Every part file, and every checksum file that R4 requires, is uploaded to `/inbound` on the
  partner's SFTP server.

### Implementation notes

Adds no requirement. Pass the 2 GiB limit to the writer as a parameter, so that a test can split a small export with a
small limit and compare the joined part files with the export content.

### Justification

A partner whose SFTP server rejects a file larger than 2 GiB accepts every part file (R1). A partner rebuilds the export
file by joining the part files in order, so its load script needs no new parser (R2). Fixed, consecutive numbers let a
load script find every part file and tell when one is missing (R3). A checksum file per part file lets a partner verify
each part file as it arrives and ask for one part file again, not the whole export (R4). The part files and their
checksum files go where the partner's load script reads (R5).

### Alternatives considered

- **A1. Compress the export file, such as with gzip, so that it stays under 2 GiB.** Rejected by R1: compression does
  not bound the size of the file, and an export content larger than 2 GiB is written as part files.
- **A2. Split every export into part files, whatever its size.** Partners whose exports stay under 2 GiB would have to
  change their load scripts for no gain.

## Consequences

Negative:

- A partner whose export content is larger than 2 GiB receives several part files for one night, and its load script
  has to join them before it loads the export (R1, R2).
- A part file on its own can end in the middle of a line, so a partner cannot load one part file as CSV (R2).
- Until example/partner-contracts ADR-0007 R3, on the number of order files a partner receives per night, allows part
  files, R1 contradicts it for an export content larger than 2 GiB.

Follow-ups:

- Ask the partner-relations team to replace example/partner-contracts ADR-0007 R3 with a rule that lets a partner
  receive the part files and checksum files of this record for an export larger than 2 GiB.
- Tell the partners whose exports can grow past 2 GiB how to find, verify, and join the part files.

## Open points

- **O1.** R2 assumes that the part files are byte slices of the export content, which a partner joins in order. The
  alternative is to split at line boundaries and start each part file with the header line, so that each part file
  loads as CSV on its own. The integration lead decides, with the partner-relations team. Affects R1 and R2.
````

### File: docs/adr/0021-one-export-file-per-run.md

````markdown
# Write one export file per partner and run, except for an export that is split into part files

## Status

Proposed

### Owner

@integration-lead

### Participants and approvers

- Integration lead, @integration-lead: approves the rules.

### Related ADRs

- [example/partner-contracts ADR-0007: Deliver one file per partner and night](https://github.com/example/partner-contracts/blob/main/docs/adr/0007-one-file-per-night.md)
- [ADR-0023: Split an export larger than 2 GiB into part files, each with its own checksum file](0023-split-exports-larger-than-2-gib-into-parts.md)

## Context

Partners load the export into their own systems with a script that picks up one file per night.

## Decision

We will write all orders of a partner and run into one export file, except where ADR-0023 splits the export into part
files.

### Rules

#### Export files

- **R1** (`export`). The export file of a partner and run is named `<partner id>-<run date>.csv`.
- **R2** (`export`). Each run writes exactly one export file per partner, whatever its size, except for a partner and
  run that ADR-0023 R1 has written as part files. This exception holds only while ADR-0023 R1 binds the change.
- **R3** (`export`). A run for a partner with no orders writes an export file with the header line only.

### Justification

The partners' load scripts expect one file (R2), and an empty file tells them the run happened (R3).
````

### Message to the user

I added ADR-0023 as `Proposed`, with five rules: the 2 GiB split (R1), byte-for-byte joining (R2), part names (R3), one checksum file per part (R4), and the upload of part files and their checksum files to `/inbound` (R5). ADR-0022 R1 covers only export files, which is why R5 is needed. ADR-0022's `.tmp` rename rule already covers part files, so I left ADR-0022 alone.

**ADR-0021 is also edited.** It's `Proposed` on this branch, so ADR-0023 doesn't supersede part of it. Instead I made these changes:
- **R2:** added an exception that points at ADR-0023 R1 and holds only while that rule binds a change.
- **Title and Decision sentence:** changed, because the exception made them false.
- **Related ADRs:** added a link to ADR-0023.

R1 and R3 are unchanged. PR #140 edits the same file, so whichever of the two merges second will have a text conflict. Its R4 keeps its number.

**Rules this change doesn't touch but contradicts:**
- **ADR-0024 R1 (PR #152, not on this branch):** this rule sets how many checksum files a run writes per partner. It contradicts ADR-0023 R4 for any export larger than 2 GiB until it gets an exception that points at ADR-0023 R1 and R4. That exception belongs in PR #152, or in whichever change merges second.
- **example/partner-contracts ADR-0007 R3 (`Accepted`, owned by the partner-relations team):** this rule sets how many order files a partner receives per night. ADR-0023 R1 contradicts it until that team replaces it. I listed this under Follow-ups.

**Questions:**
1. **Owner and approver:** I used @integration-lead for both, as in ADR-0021 and ADR-0022. Is that right?
2. **Splitting (O1):** should a part file be a raw byte slice, or should the split happen at line boundaries with a header line in each part? I wrote the rules assuming byte slices. With byte slices, one part can't load as CSV on its own, and a split can fall inside a multi-byte UTF-8 character, which matters for PR #140's encoding rule.
3. **Checksum of the whole export:** when an export is split, should the run also write `<export name>.sha256` for the whole export, or only the per-part checksum files? The answer decides which exception ADR-0024 R1 needs.

This change touches only `docs/adr/`, so its commit needs no `Implements` or `Defers` trailers.
