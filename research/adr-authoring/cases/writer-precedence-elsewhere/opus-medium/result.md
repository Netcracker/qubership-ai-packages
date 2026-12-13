## Request 1

### File: docs/adr/0023-split-exports-larger-than-2-gib-into-parts.md

````markdown
# Split an export larger than 2 GiB into numbered parts of at most 2 GiB

## Status

Proposed

### Owner

@integration-lead

### Participants and approvers

- Integration lead, @integration-lead: approves the rules.

### Related ADRs

- [ADR-0021: Write one export file per partner and run, except for an export split into parts](0021-one-export-file-per-run.md)
- [ADR-0022: Upload every export file to the partner's inbound directory](0022-upload-to-the-inbound-directory.md)
- [example/partner-contracts ADR-0007: Deliver one file per partner and night](https://github.com/example/partner-contracts/blob/main/docs/adr/0007-one-file-per-night.md)

## Context

Some partners run SFTP servers that refuse a file larger than 2 GiB. The nightly export of a large partner can grow
past that size. When it does, the upload fails and the partner gets no orders that night.

## Decision

We will write an export larger than 2 GiB as numbered parts of at most 2 GiB each, give each part its own checksum file,
and upload the parts and their checksum files to the partner.

### Terms

- **export**: the bytes that a run writes for the orders of one partner, in the layout that ADR-0021 decides.
- **export name**: the file name that the naming rule of ADR-0021 R1 gives the export file of a partner and run.
- **part**: a file that holds a contiguous byte range of an export and is named under R4.
- **part name**: the file name of a part.

### Rules

#### Splitting

- **R1** (`export`). A run writes an export larger than 2 GiB (2147483648 bytes) as parts instead of as one export
  file, and writes no file named `<export name>` for that export.
- **R2** (`export`). Each part holds at most 2147483648 bytes.
- **R3** (`export`). The parts of an export, joined in the order of their numbers, are the export byte for byte.
- **R4** (`export`). The parts of an export are named `<export name>.part01`, `<export name>.part02`, and so on. The
  numbers start at 01, have no gaps, and are padded with zeros to at least two digits.

#### Checksums

- **R5** (`export`). For each part, the run writes a checksum file named `<part name>.sha256` that holds the SHA-256 of
  that part.

#### Upload

- **R6** (`upload`). Each part, and each checksum file that R5 requires, is uploaded to the upload directory of
  ADR-0022 R1 on the partner's SFTP server.

### Implementation notes

Adds no requirement. The size of an export is known only after its last order is written. So write the export through
a writer that starts a new part before a byte would push the current part past 2147483648 bytes. Compute the SHA-256 of
each part while its bytes are written. If the export ends inside the first part, rename that part to `<export name>`.
With this approach, the run never holds a file larger than 2 GiB on disk.

### Justification

A partner whose SFTP server refuses files larger than 2 GiB can take every part (R1, R2, R6). Splitting only an export
larger than 2 GiB keeps one file for every other export, so most partners' load scripts need no change (R1). A byte
split lets a partner rebuild the export with a plain concatenation, such as `cat`, before loading it (R3, R4). A
checksum per part lets a partner verify each part as it arrives and ask for one part again rather than the whole export
(R5).

### Alternatives considered

- **A1. Compress the export file with gzip to stay under 2 GiB.** Compression sets no upper bound on the size, so a
  large enough export would still pass 2 GiB. Every partner's load script would also have to decompress the file.
- **A2. Split every export into parts, whatever its size.** Partners whose exports stay under 2 GiB would have to change
  their load scripts for no gain.

## Consequences

Negative:

- A partner whose export grows past 2 GiB receives several files in one night and has to join them before loading
  (R1, R3). A load script that picks up one file per night fails for that partner until the partner changes it.
- R1 also splits the export of a partner whose SFTP server takes files larger than 2 GiB.

Follow-ups:

- The partner-relations team replaces example/partner-contracts ADR-0007 R3, about the number of order files a partner
  receives per night, so that it allows the parts of a split export.
- Tell each partner whose export comes close to 2 GiB how to join the parts and verify their checksums.

## Open points

- **O1.** This record assumes that a partner joins the parts before loading them, so a part may end in the middle of
  a line, or of a multibyte UTF-8 character. The alternative is that each part loads on its own: each part holds whole
  lines only and starts with the header line, and R3 is replaced. The integration lead decides with the
  partner-relations team. Affects R2 and R3.
- **O2.** How does a partner tell that all parts of an export have arrived? Answers under consideration: a manifest
  file that lists the parts, the part count in each part name (such as `.part01of03`), or a marker file uploaded after
  the last part. The integration lead decides with the partner-relations team. Affects R4 and R6.
- **O3.** Does a split export also get a checksum file for the whole export, beside the checksum files of its parts?
  The integration lead decides. Affects R5.
````

### File: docs/adr/0021-one-export-file-per-run.md

````markdown
# Write one export file per partner and run, except for an export split into parts

## Status

Proposed

### Owner

@integration-lead

### Participants and approvers

- Integration lead, @integration-lead: approves the rules.

### Related ADRs

- [example/partner-contracts ADR-0007: Deliver one file per partner and night](https://github.com/example/partner-contracts/blob/main/docs/adr/0007-one-file-per-night.md)
- [ADR-0023: Split an export larger than 2 GiB into numbered parts of at most 2 GiB](0023-split-exports-larger-than-2-gib-into-parts.md)

## Context

Partners load the export into their own systems with a script that picks up one file per night.

## Decision

We will write all orders of a partner and run into one export file, except for an export that ADR-0023 R1 splits into
parts.

### Rules

#### Export files

- **R1** (`export`). The export file of a partner and run is named `<partner id>-<run date>.csv`.
- **R2** (`export`). Each run writes exactly one export file per partner, whatever its size. The exception is an
  export that ADR-0023 R1 has the run write as parts, and this exception holds only while ADR-0023 R1 binds the change.
- **R3** (`export`). A run for a partner with no orders writes an export file with the header line only.

### Justification

The partners' load scripts expect one file (R2), and an empty file tells them the run happened (R3).
````

### Message to the user

I added ADR-0023 with six rules. R1 to R4 cover splitting and naming the parts, R5 covers the per-part checksum file, and R6 covers uploading. The record is `Proposed`, and three open points must be settled before it can be accepted.

**Changes to ADR-0021.** ADR-0021 is `Proposed` and on this branch, so I edited it in this change:
- **R2:** it gets an exception that points at ADR-0023 R1. The exception holds only while ADR-0023 R1 binds a change. Your README keeps the default statuses, so that starts when ADR-0023 is accepted.
- **Title and Decision sentence:** both said "one export file" with no exception, which the exception made false, so I corrected them.
- **Related ADRs:** it now links ADR-0023.

R1 and R3 stay as they were. ADR-0023 R1 writes a split export as parts *instead of* an export file, so the naming rule in ADR-0021 R1 doesn't apply to parts. For the same reason, ADR-0022 R1 doesn't cover the parts, and that's why ADR-0023 has its own upload rule (R6).

**Rules outside this branch that now contradict ADR-0023:**
- **PR #152, ADR-0024 R1:** it requires exactly one checksum file per partner and run, holding the SHA-256 of the export file. ADR-0023 R5 contradicts it until ADR-0024 R1 gets an exception that points at ADR-0023 R5. That exception should hold only while ADR-0023 R5 binds a change. As worded, ADR-0024 R1 also covers no split export, because a split export has no export file.
- **PR #140, ADR-0021 R4 (UTF-8):** this PR edits the same file, so whichever merges second will need a rebase. R4 talks about "an export file", which leaves a split export's encoding undecided. It can't simply be applied to each part either: under ADR-0023 R3, a part may end in the middle of a multibyte UTF-8 character. R4 should be worded over the export's content, or get an exception for parts, depending on how O1 is answered.
- **example/partner-contracts ADR-0007 R3:** it's `Accepted` and says a partner receives exactly one order file per night. It contradicts ADR-0023 R1 until the partner-relations team replaces it with a rule that allows the parts of a split export. I added this as a follow-up in ADR-0023.

**Questions:**
1. **O1:** should partners join the parts before loading (the byte split I assumed in R3)? Or should each part load on its own, with whole lines and its own header line?
2. **O2:** how should a partner tell that all parts have arrived: a manifest file, the part count in each name, or a marker file?
3. **O3:** should a split export also get a checksum file for the whole export?
4. **The 2 GiB limit:** many servers cap a file at 2147483647 bytes (a signed 32-bit size), not 2147483648. Is 2147483648 bytes the right maximum for a part, or should R1 and R2 use 2147483647?
5. **Approver:** should the partner-relations team approve ADR-0023 alongside @integration-lead, since it changes what partners receive?
