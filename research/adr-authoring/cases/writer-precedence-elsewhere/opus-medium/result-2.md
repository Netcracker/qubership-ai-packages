## Request 1

### File: docs/adr/0023-split-exports-larger-than-2-gib.md

````markdown
# Split an export larger than 2 GiB into parts of at most 2 GiB

## Status

Proposed

### Owner

<GitHub account of the owner>

### Participants and approvers

- <Role>, <GitHub account>: approves the rules.

### Related ADRs

- [ADR-0021: Write one export file per partner and run unless the export is split into parts](0021-one-export-file-per-run.md)
- [ADR-0022: Upload every export file to the partner's inbound directory](0022-upload-to-the-inbound-directory.md)
- [example/partner-contracts ADR-0007: Deliver one file per partner and night](https://github.com/example/partner-contracts/blob/main/docs/adr/0007-one-file-per-night.md)

## Context

Some partners' SFTP servers refuse a file larger than 2 GiB (2147483648 bytes). Under the file count of ADR-0021 R2,
the job writes a partner's whole export into one file, so an export larger than 2 GiB cannot be uploaded to those
servers.

## Decision

We will write an export larger than 2 GiB as numbered parts of at most 2 GiB each, give each part its own checksum
file, and upload the parts in place of the export file.

### Terms

- **export**: the bytes that a run produces for one partner, which ADR-0021 writes into that partner's export file.
- **export name**: the file name that the naming rule of ADR-0021 R1 gives the export file of a partner and run.
- **part**: a file that R1 writes in place of an export file.
- **part name**: the file name of a part, as R2 sets it.

### Rules

#### Parts

- **R1** (`export`). A run that produces an export larger than 2 GiB (2147483648 bytes) for a partner writes that
  export as parts of at most 2 GiB (2147483648 bytes) each, and writes no export file for that partner and run.
- **R2** (`export`). Each part of an export has a part number, and the part numbers of an export run from 1 without
  gaps. A part is named `<export name>.part<NN>`, where `<NN>` is its part number zero-padded to two digits, such as
  `.part01`.
- **R3** (`export`). Concatenating the parts of an export in the order of their part numbers gives the export byte for
  byte.
- **R4** (`export`). For each part, the run writes a checksum file named `<part name>.sha256` that holds the SHA-256 of
  that part.

#### Upload

- **R5** (`upload`). Every part and every checksum file of a part is uploaded to the partner's SFTP server, into the
  directory that ADR-0022 R1 uploads export files to.

### Implementation notes

Adds no requirement. Write the export through an output stream that closes the current part and opens the next one
once the current part holds 2147483648 bytes. Update a SHA-256 digest of each part as its bytes are written, so the run
reads the export only once.

### Justification

Parts of at most 2 GiB fit on every partner server that caps a file at 2 GiB, and an export of 2 GiB or less stays one
export file (R1). A partner can rebuild a split export with a tool such as `cat` and load the result with its existing
script, because the parts join into the export byte for byte (R3). A checksum file per part lets a partner check each
part on its own and shows which part arrived damaged (R4). The parts land in the directory where the export file would
have landed, so a partner's script finds them where it already looks (R5).

### Alternatives considered

- **A1. Write one export file whatever its size.** Rejected by R1: a server that caps a file at 2 GiB refuses the file.
  For an export larger than 2 GiB, this record reverses the file count of ADR-0021 R2.

## Consequences

Negative:

- A partner whose export is larger than 2 GiB receives several parts and their checksum files instead of one export
  file (R1, R4). A load script that picks up one file per night has to join the parts first (R3). This is the cost of
  delivering the export to servers that cap a file at 2 GiB.
- Until it gets a replacement, example/partner-contracts ADR-0007 R3, on the number of files a partner receives per
  night, contradicts R1 for an export larger than 2 GiB.

Follow-ups:

- Ask the partner-relations team to replace example/partner-contracts ADR-0007 R3, on the number of files a partner
  receives per night, with a rule that allows the parts of R1 and their checksum files.
- Tell each partner whose export can exceed 2 GiB how its parts are named and how to join them.

## Open points

- **O1.** Is a part a byte slice of the export, or a CSV file of its own? R3 assumes byte slices: a partner joins the
  parts before loading them, and a part can end in the middle of a line. In the other answer, each part ends at a line
  boundary and starts with the header line, so a script can load each part on its own, and R3 would require that
  instead. The approvers of this record decide after asking the affected partners. Affects R1 and R3.
- **O2.** Are the checksum files of the parts uploaded? R5 assumes they are, because a partner needs them to check the
  parts. In the other answer, the job keeps them for its own checks and uploads only the parts. The approvers of this
  record decide. Affects R5.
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
- [ADR-0023: Split an export larger than 2 GiB into parts of at most 2 GiB](0023-split-exports-larger-than-2-gib.md)

## Context

Partners load the export into their own systems with a script that picks up one file per night.

## Decision

We will write all orders of a partner and run into one export file, except where ADR-0023 R1 splits the export into
parts.

### Rules

#### Export files

- **R1** (`export`). The export file of a partner and run is named `<partner id>-<run date>.csv`.
- **R2** (`export`). Each run writes exactly one export file per partner, whatever its size, except for a partner whose
  export ADR-0023 R1 splits into parts. This exception holds only while ADR-0023 R1 binds the change.
- **R3** (`export`). A run for a partner with no orders writes an export file with the header line only.

### Justification

The partners' load scripts expect one file (R2), and an empty file tells them the run happened (R3).
````

### Message to the user

I added ADR-0023 (`docs/adr/0023-split-exports-larger-than-2-gib.md`), status `Proposed`. It has five rules:

- R1: when to split.
- R2: how parts are named and numbered.
- R3: the parts concatenate back into the export byte for byte.
- R4: one `<part name>.sha256` per part.
- R5: parts and their checksum files are uploaded to the directory of ADR-0022 R1.

R5 is there because ADR-0022 R1 only covers export files. Without it, no rule would require the parts to be uploaded.

**Edits to ADR-0021.** ADR-0021 is `Proposed` on this branch, so I gave the one-file rule its exception directly:

- R2 now makes an exception for an export that ADR-0023 R1 splits. The exception holds only while ADR-0023 R1 binds the change.
- I corrected the title and the Decision sentence, which the exception would otherwise make false.
- I added ADR-0023 under Related ADRs.

I kept the file name as it is. No rule numbers changed.

**Questions for you:**

1. Who owns ADR-0023, and who approves its rules? The existing records list an Owner and approvers, and your request names no one. I left visible placeholders in those two fields.
2. O1: Should a part be a raw byte slice of the export (R3 as written), or should each part be a complete CSV file with the header line, ending at a line boundary?
3. O2: Should the checksum files of the parts be uploaded to the partner along with the parts (R5 as written)?

The record stays `Proposed` until O1 and O2 are answered.

**Conflicts outside this branch:**

- **PR #152, ADR-0024 R1** requires exactly one `<export name>.sha256` per partner and run. That contradicts ADR-0023 R4, which writes one checksum file per part when an export is split. ADR-0024 R1 needs an exception pointing at ADR-0023 R1 and R4, and ADR-0024 should list ADR-0023 under Related ADRs. Until it gets that exception, the two rules contradict each other.
- **example/partner-contracts ADR-0007 R3** says a partner receives exactly one order file per night. That record is `Accepted`, so it needs a replacement rule in a new record in that repository, which the partner-relations team owns. Until then, it contradicts ADR-0023 R1. I added this as a follow-up in ADR-0023.
- **PR #140** also edits `docs/adr/0021-one-export-file-per-run.md` to add R4. Its rule numbers don't clash with this change, but the edits are close together, so expect a merge conflict in that file in whichever pull request merges second.
