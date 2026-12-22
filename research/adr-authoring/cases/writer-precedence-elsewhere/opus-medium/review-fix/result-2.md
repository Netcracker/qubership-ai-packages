## Request 1

### File: docs/adr/0023-split-an-export-file-larger-than-2-gib-into-parts.md

````markdown
# Split an export file larger than 2 GiB into parts of at most 2 GiB

## Status

Proposed

### Owner

@integration-lead

### Participants and approvers

- Integration lead, @integration-lead: approves the rules.

### Related ADRs

- [ADR-0021: Write one export file per partner and run, except where it is split into parts](0021-one-export-file-per-run.md)
- [ADR-0022: Upload every export file to the partner's inbound directory](0022-upload-to-the-inbound-directory.md)
- [example/partner-contracts ADR-0007: Deliver one file per partner and night](https://github.com/example/partner-contracts/blob/main/docs/adr/0007-one-file-per-night.md)

## Context

Some partners' SFTP servers refuse a file larger than 2 GiB (2147483648 bytes). Those partners can't take an export
file above that size. ADR-0021 R2 sets how many export files a run writes per partner, and ADR-0021 R1 sets their
names.

The partners' load scripts pick up one file per night.

## Decision

We will write an export file larger than 2 GiB as numbered parts of at most 2 GiB, each with its own checksum file, and
upload the parts in place of the export file.

### Terms

- **export name**: the file name that ADR-0021 R1 gives the export file of a partner and run.
- **part**: a file that R1 writes in place of an export file.

### Rules

#### Parts

- **R1** (`export`). Where the export file of a partner and run would be larger than 2147483648 bytes (2 GiB), the run
  writes parts in place of that export file and writes no export file for that partner and run. The parts are
  consecutive byte ranges of the export file, each at most 2147483648 bytes, and their concatenation in part-number
  order is the export file byte for byte.
- **R2** (`export`). A part is named `<export name>.partNN`, where `NN` is the part's number: `01` for the part that
  holds the first byte of the export file, counting up by one in byte order, zero-padded to two digits.
- **R3** (`export`). For each part, the run writes a checksum file named `<part name>.sha256`, where `<part name>` is
  the file name of the part, and the checksum file holds the SHA-256 of that part.

#### Upload

- **R4** (`upload`). Each part and the checksum file of each part are uploaded to the directory that ADR-0022 R1
  uploads an export file to.

### Implementation notes

Adds no requirement. Write the parts while writing the CSV: start the next part when the current one reaches
2147483648 bytes, and compute the SHA-256 of each part as its bytes are written. This way the run never holds a whole
export file above 2 GiB on disk.

### Justification

Parts of at most 2 GiB fit the SFTP servers that cap a file at 2 GiB (R1, R4). The run writes no export file beside
the parts, so it never uploads a file that those servers refuse (R1). Splitting by byte range leaves the content
unchanged, so a partner who concatenates the parts in number order gets the export file that ADR-0021 describes (R1).
Zero-padded numbers sort by name in part order (R2). A checksum file per part lets a partner check each part as soon as
it arrives (R3).

### Alternatives considered

- **A1. Write and upload one export file of any size.** Rejected by R1: a partner whose SFTP server caps a file at
  2 GiB cannot take an export file above that size.

## Consequences

Negative:

- On a night when the export is larger than 2 GiB, a partner receives several files instead of one, and its load
  script has to concatenate the parts before loading them (R1). Until a partner changes its script, its load fails on
  those nights. In return, partners whose servers cap a file at 2 GiB receive the export at all.
- R1 contradicts example/partner-contracts ADR-0007 R3, on the number of order files a partner receives per night,
  until that rule is replaced.

Follow-ups:

- With the partner-relations team, write a record in example/partner-contracts that replaces example/partner-contracts
  ADR-0007 R3, on the number of order files a partner receives per night, for an export file that R1 writes as parts.
- Ask each partner whose export can exceed 2 GiB to change its load script to concatenate the parts.

## Open points

- **O1.** Where a part ends. One answer is a byte boundary, as R1 assumes: then the parts form a CSV file only once
  they are concatenated. The other is a line boundary, with the header line repeated in each part: then each part is a
  CSV file that a load script reads on its own. The integration lead decides, with the partners whose servers cap a file
  at 2 GiB. Affects R1.
- **O2.** How a partner's load script tells that it has every part of a night's export. The candidates are the upload
  order, such as uploading every checksum file after the last part; a manifest file that lists the parts; or no signal,
  which leaves the script to wait. The integration lead decides. Affects R4, and may add a rule.
````

### File: docs/adr/0021-one-export-file-per-run.md

````markdown
# Write one export file per partner and run, except where it is split into parts

## Status

Proposed

### Owner

@integration-lead

### Participants and approvers

- Integration lead, @integration-lead: approves the rules.

### Related ADRs

- [example/partner-contracts ADR-0007: Deliver one file per partner and night](https://github.com/example/partner-contracts/blob/main/docs/adr/0007-one-file-per-night.md)
- [ADR-0023: Split an export file larger than 2 GiB into parts of at most 2 GiB](0023-split-an-export-file-larger-than-2-gib-into-parts.md)

## Context

Partners load the export into their own systems with a script that picks up one file per night.

## Decision

We will write all orders of a partner and run into one export file, except where ADR-0023 R1 writes that export file as
parts.

### Rules

#### Export files

- **R1** (`export`). The export file of a partner and run is named `<partner id>-<run date>.csv`.
- **R2** (`export`). Each run writes exactly one export file per partner, whatever its size, except for an export file
  that ADR-0023 R1 writes as parts. This exception holds only while ADR-0023 R1 binds the change.
- **R3** (`export`). A run for a partner with no orders writes an export file with the header line only.

### Justification

The partners' load scripts expect one file (R2), and an empty file tells them the run happened (R3).
````

### Message to the user

I added ADR-0023 as a `Proposed` record. It has four rules: split above 2147483648 bytes (R1), part names (R2), one checksum file per part (R3), and upload of the parts and their checksum files to the directory from ADR-0022 (R4).

**Records and rules I edited on this branch.** ADR-0021 is `Proposed` here, so its R2 now carries an exception that points at ADR-0023 R1. The exception holds only while ADR-0023 R1 binds a change. That exception made ADR-0021's title and Decision sentence false, so I corrected both and added ADR-0023 to its Related ADRs. The filename stays the same, so existing links still work. ADR-0022 needed no change.

**Conflicts outside this branch:**

- **example/partner-contracts ADR-0007 R3** is `Accepted` and requires exactly one order file per partner per night. ADR-0023 R1 contradicts it until the partner-relations team writes a record that replaces that rule for split exports. I added this as a follow-up and as a cost under Negative. They are effectively approvers of this change.
- **PR #152, ADR-0024 R1** requires exactly one checksum file per partner, `<export name>.sha256`, for the export file. For a split export, ADR-0023 R1 writes no export file, and R3 writes one checksum file per part. The two rules contradict each other until ADR-0024 R1 gets an exception that points at ADR-0023 R1 and R3. That exception must hold only while those rules bind.
- **PR #140, ADR-0021 R4 (UTF-8)** edits the same file as this branch. The changes touch different lines, but whichever PR merges second needs a rebase. There's also a gap: under ADR-0023 R1, a split export has no export file, so R4 wouldn't cover the parts. With byte splitting, a single part can also end in the middle of a UTF-8 character. Settling O1 settles how R4 should read.

**Open points that block acceptance:** O1 (whether a part ends at a byte boundary or a line boundary) and O2 (how a partner's load script tells that it has every part).

**Questions:**

1. Is @integration-lead the owner and only approver of ADR-0023, or should the partner-relations team be listed too? I copied the metadata from ADR-0021.
2. Is the partners' limit exactly 2147483648 bytes? Some servers that advertise "2 GB" refuse anything above 2147483647 bytes. With that limit, a full part of exactly 2 GiB would be refused.
3. For a split export, should ADR-0024 still write a `<export name>.sha256` for the whole content beside the per-part checksum files, or none? This decides the exception that ADR-0024 R1 needs.
4. Should the checksum file hold only the hex digest, or a `sha256sum`-style line with the part name? It should match ADR-0024, so whichever format that record settles on should apply here too.
