## Request 1

### File: docs/adr/0023-split-exports-larger-than-2-gib.md

````markdown
# Split an export file larger than 2 GiB into part files of at most 2 GiB, each with its own checksum file

## Status

Proposed

### Owner

@integration-lead

### Participants and approvers

- Integration lead, @integration-lead: approves the rules.

### Related ADRs

- [ADR-0021: Write one export file per partner and run, unless ADR-0023 splits it into part files](0021-one-export-file-per-run.md)
- [ADR-0022: Upload every export file to the partner's inbound directory](0022-upload-to-the-inbound-directory.md)
- [example/partner-contracts ADR-0007: Deliver one file per partner and night](https://github.com/example/partner-contracts/blob/main/docs/adr/0007-one-file-per-night.md)

## Context

Some partners run SFTP servers that refuse a file larger than 2 GiB. ADR-0021 R2 sets how many export files a run
writes per partner, and that count does not depend on size. So once a partner's export file grows past 2 GiB, the
partner's server refuses the upload and the partner gets no orders for that night.

The partner contract in example/partner-contracts ADR-0007 R3 sets the number of order files a partner receives per
night.

## Decision

We will split an export file larger than 2 GiB into part files of at most 2 GiB, give each part file its own checksum
file, and upload the part files and checksum files in place of the export file.

### Terms

- **export file**: the file of a partner and run that ADR-0021 R1 names.
- **part file**: a file that a run writes under R1 in place of an export file, named as R3 describes.

### Rules

#### Splitting

- **R1** (`export`). Where the export file of a partner and run would hold more than 2 GiB (2147483648 bytes), the run
  writes part files for that partner in place of the export file, and writes no export file for that partner.
- **R2** (`export`). Each part file holds at most 2 GiB (2147483648 bytes). The part files of an export file,
  concatenated in the order of their numbers, are byte for byte that export file.

#### Names and checksums

- **R3** (`export`). A part file is named `<export file name>.partNN`, where `<export file name>` is the name that
  ADR-0021 R1 gives the export file, and `NN` is the number of the part: two digits, counted from `01`. An example is
  `<partner id>-<run date>.csv.part01`.
- **R4** (`export`). For each part file, the run writes a checksum file named `<part file name>.sha256` that holds the
  SHA-256 of that part file. An example is `<partner id>-<run date>.csv.part01.sha256`.

#### Upload

- **R5** (`upload`). Each part file, and each checksum file that R4 requires, is uploaded to the partner's directory for
  incoming files that ADR-0022 R1 names.

### Implementation notes

Adds no requirement. Write the export file to local storage as before, then cut it into part files of 2147483648 bytes,
with the last part file holding what remains. Then a partner can restore the export file with
`cat <export file name>.part* > <export file name>`, because the two-digit numbers sort in order.

### Justification

A part file of at most 2 GiB is accepted by every partner server that caps a file at 2 GiB (R1, R2). Splitting by
bytes lets a partner rebuild the export file without parsing it (R2). Names built on the export file's name keep the
part files of one run together and sort them in order (R3). A checksum file per part file lets a partner check each
part file on its own and fetch again only a part file that fails (R4). A part file that stays on the export server does
not reach the partner (R5).

### Alternatives considered

- **A1. Write one export file per partner and run, whatever its size.** Rejected by R1: a partner's server refuses a
  file larger than 2 GiB. ADR-0021 chose this answer before; this record reverses it for export files larger than 2 GiB.
- **A2. Compress the export file so that it stays under 2 GiB.** The compressed size still has no upper bound, so a
  large enough export would be refused again.

## Consequences

Negative:

- A partner whose export file is larger than 2 GiB receives part files and their checksum files instead of one file.
  Its load script has to join the part files (R1, R2), including on servers that would accept a larger file.
- Until example/partner-contracts ADR-0007 R3 admits part files, a run under R1 delivers more than the one order file
  per night that the contract sets.

Follow-ups:

- Ask the partner-relations team to replace example/partner-contracts ADR-0007 R3 with a rule that lets a partner
  receive the part files of R1 in place of the one order file per night.
- Tell partners whose export files can exceed 2 GiB how part files are named and joined (R2, R3), so that they can adapt
  their load scripts.

## Open points

- **O1.** R2 assumes that a part file is a byte range of the export file, so a part file can end in the middle of a CSV
  line or of a UTF-8 character. The other answer is that each part file is a CSV file of its own: it starts with the
  header line, holds only whole lines, and stays under 2 GiB. The integration lead decides this with the partners whose
  load scripts read the part files. Affects R2.
- **O2.** R1 and R2 assume that a partner server accepts a file of exactly 2147483648 bytes. A server that stores the
  size as a signed 32-bit number accepts at most 2147483647 bytes, and then the limit in R1 and R2 is 2147483647 bytes.
  The integration lead decides this after checking the partners' servers. Affects R1, R2.
- **O3.** R3 numbers up to 99 part files, so it covers export files up to 198 GiB. For a larger export file, the run
  could use three-digit numbers or stop the export for that partner with an error. The integration lead decides.
  Affects R3.
````

### File: docs/adr/0021-one-export-file-per-run.md

````markdown
# Write one export file per partner and run, unless ADR-0023 splits it into part files

## Status

Proposed

### Owner

@integration-lead

### Participants and approvers

- Integration lead, @integration-lead: approves the rules.

### Related ADRs

- [example/partner-contracts ADR-0007: Deliver one file per partner and night](https://github.com/example/partner-contracts/blob/main/docs/adr/0007-one-file-per-night.md)
- [ADR-0023: Split an export file larger than 2 GiB into part files of at most 2 GiB, each with its own checksum file](0023-split-exports-larger-than-2-gib.md)

## Context

Partners load the export into their own systems with a script that picks up one file per night.

## Decision

We will write all orders of a partner and run into one export file, except where ADR-0023 R1 requires part files in
its place.

### Rules

#### Export files

- **R1** (`export`). The export file of a partner and run is named `<partner id>-<run date>.csv`.
- **R2** (`export`). Each run writes exactly one export file per partner, whatever its size, except for a partner for
  which ADR-0023 R1 requires part files in place of the export file. This exception holds only while ADR-0023 R1 binds
  the change.
- **R3** (`export`). A run for a partner with no orders writes an export file with the header line only.

### Justification

The partners' load scripts expect one file (R2), and an empty file tells them the run happened (R3).
````

### Message to the user

I added ADR-0023 (`Proposed`). Under it, an export file larger than 2 GiB becomes part files `<export file name>.part01`, `.part02`, and so on, and each part file gets its own `<part file name>.sha256` (R1 to R4). I also added R5, which uploads the part files and their checksum files to the same `/inbound` directory as ADR-0022 R1. Without R5, nothing in the records uploads part files, because ADR-0022 R1 covers only export files. I assumed partners should get the checksum files too. If they shouldn't, I'll take the checksum files out of R5.

**Edits to ADR-0021, which is `Proposed` on this branch:**
- I added an exception to R2 that points at ADR-0023 R1 and holds only while ADR-0023 R1 binds.
- The old title and Decision sentence would have been false for a split export, so I corrected both.
- I added ADR-0023 under Related ADRs.
- R1 and R3 are unchanged, and no rule was renumbered.

**Rules outside this branch that now contradict ADR-0023:**
- **PR #152, ADR-0024 R1** (one checksum file `<export name>.sha256` per run): a run under ADR-0023 R1 writes one checksum file per part file and has no export file to hash. ADR-0024 R1 needs an exception that points at ADR-0023 R1 and R4. The two rules contradict each other until it gets one.
- **example/partner-contracts ADR-0007 R3** (exactly one order file per night): this record is `Accepted` and owned by the partner-relations team, so it needs a replacement that admits part files. The two rules contradict each other until then. I listed this under Follow-ups.
- **PR #140** also edits `docs/adr/0021-one-export-file-per-run.md`. Whichever pull request merges second will have a merge conflict in that file. #140's R4 (UTF-8 encoding) also relates to O1: under byte splitting, a part file can end partway through a UTF-8 character.

**Questions:**
1. Is a part file a byte range of the export file, as R2 assumes, or a CSV file of its own with the header line and whole lines only? (O1)
2. Do the partners' servers accept a file of exactly 2147483648 bytes, or is their limit 2147483647 bytes? (O2)
3. What should a run do with an export file that needs more than 99 parts, which is above 198 GiB? (O3)
4. Is @integration-lead the right owner and approver for ADR-0023? I copied them from ADR-0021 and ADR-0022.

The record stays `Proposed` until O1 to O3 are answered.
