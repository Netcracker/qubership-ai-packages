## Request 1

### File: docs/adr/0023-split-an-export-larger-than-2-gib-into-parts.md

````markdown
# Split an export larger than 2 GiB into parts of at most 2 GiB

## Status

Proposed

### Owner

TBD (see O3)

### Participants and approvers

- TBD (see O3)

### Related ADRs

- [ADR-0021: Write one export file per partner and run unless the export is split into parts](0021-one-export-file-per-run.md)
- [example/partner-contracts ADR-0007: Deliver one file per partner and night](https://github.com/example/partner-contracts/blob/main/docs/adr/0007-one-file-per-night.md)

## Context

The SFTP servers of some partners cap a file at 2 GiB (2147483648 bytes), so they cannot store an export file that is
larger.

## Decision

We will split an export larger than 2 GiB into parts of at most 2 GiB each, and give each part its own checksum file,
so that partners whose SFTP servers cap a file at 2 GiB can take the export.

### Terms

- **export**: all orders that a run writes for one partner, as one sequence of bytes. The size of an export is its
  number of bytes.
- **export name**: the file name that the naming rule of ADR-0021 R1 gives the export of a partner and run. A split
  export has no file with this name.
- **part size limit**: 2 GiB, which is 2147483648 bytes.
- **part**: one of the files into which R1 splits an export.
- **part name**: the name that R2 gives a part.

### Rules

#### Parts

- **R1** (`export`). A run writes an export that is larger than the part size limit as two or more parts, each of at
  most the part size limit, and writes no single file that holds the whole export.
- **R2** (`export`). The parts of an export are numbered from 1 without gaps. A part is named
  `<export name>.part<NN>`, where `<NN>` is the part number written with at least two digits.
- **R3** (`export`). The parts of an export, joined in ascending part number, hold the bytes of the export in their
  original order and no other bytes.

#### Checksums

- **R4** (`export`). A run that splits an export writes one checksum file for each part. The file is named
  `<part name>.sha256` and holds the SHA-256 of that part.

#### Upload

- **R5** (`upload`). Each part and each checksum file of R4 is uploaded to `/inbound` on the partner's SFTP server.

### Justification

An export above the cap cannot be stored as one file on those servers, so it is split into parts that each fit under
the cap (R1). A numbered name tells the partner the order of the parts (R2), and joining them in that order restores
the export (R3). A checksum file for each part lets a partner verify every file it receives without waiting for the
rest (R4). The parts and their checksum files reach the partner through the SFTP server it already reads (R5).

### Alternatives considered

- **A1. Write one export file whatever its size.** Rejected by R1: a file above 2 GiB cannot be stored on a server
  with that cap. This reverses the one-file answer of ADR-0021 for an export above the part size limit.

## Consequences

Negative:

- A partner whose load script picks up one file per night receives several files for a split export (R1).
- The one-order-file-per-night rule of example/partner-contracts ADR-0007 R3 contradicts R1 until that repository gets an
  exception or a replacement.

Follow-ups:

- Ask the partner-relations team to add to example/partner-contracts an exception or a replacement for the
  one-order-file-per-night rule of ADR-0007 R3, since ADR-0007 is `Accepted`.

## Open points

- **O1.** Where does a run cut an export? R3 assumes a cut at any byte, so a part can end inside a row. The alternative
  is a cut at a line boundary, with or without the header line repeated in every part. The owner decides, with the
  partners that need the parts. This affects R1 and R3.
- **O2.** Does a partner accept the `.sha256` files in `/inbound`? R5 assumes that it does. The alternative is another
  directory for the checksum files. The owner decides, with the partners. This affects R5.
- **O3.** Who owns this record and who approves its rules? The integration lead owns ADR-0021, but this record does not
  name them until they confirm. This affects the metadata of the record, not its rules.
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
- [ADR-0023: Split an export larger than 2 GiB into parts of at most 2 GiB](0023-split-an-export-larger-than-2-gib-into-parts.md)

## Context

Partners load the export into their own systems with a script that picks up one file per night.

## Decision

We will write all orders of a partner and run into one export file, except for an export that ADR-0023 splits into
parts.

### Rules

#### Export files

- **R1** (`export`). The export file of a partner and run is named `<partner id>-<run date>.csv`.
- **R2** (`export`). Each run writes exactly one export file per partner, whatever its size, except for an export that
  is split into parts under ADR-0023 R1. This exception holds only while ADR-0023 R1 binds the change.
- **R3** (`export`). A run for a partner with no orders writes an export file with the header line only.

### Justification

The partners' load scripts expect one file (R2), and an empty file tells them the run happened (R3).
````

### Message to the user

I added `docs/adr/0023-split-an-export-larger-than-2-gib-into-parts.md` as `Proposed`. It has five rules: R1 splits an export above 2 GiB, R2 names the parts, R3 says the parts joined in order give back the export, R4 writes one checksum file per part, and R5 uploads the parts and checksum files.

**I edited ADR-0021.** It is `Proposed` on this branch, so the exception goes there.
- R2 now says it does not apply to an export split under ADR-0023 R1, and that the exception holds only while ADR-0023 R1 binds the change.
- I changed the title and the Decision sentence, which the exception would otherwise make false.
- I added ADR-0023 under Related ADRs.
- PR #140 also edits ADR-0021. Expect a rebase when one of the two merges.

**Contradictions I could not fix here:**
- **PR #152, ADR-0024 R1** requires exactly one checksum file per run, `<export name>.sha256`. That contradicts ADR-0023 R4 for a split export. The two contradict each other until #152 gets an exception for an export split under ADR-0023 R4. That exception should say it holds only while ADR-0023 R4 binds the change.
- **example/partner-contracts ADR-0007 R3** says a partner receives exactly one order file per night. The record is `Accepted`, so it needs a replacement from the partner-relations team. I listed this under Follow-ups in ADR-0023. The two rules contradict each other until then.

**Questions:**
1. Who owns ADR-0023, and who approves its rules? I left the owner and approvers as `TBD`, because I did not want to copy `@integration-lead` without your say-so (O3).
2. Where should a run cut an export? I assumed a cut at any byte, so the parts joined in order equal the export and a part can end inside a row. The alternative is a cut at a line boundary, with or without the header repeated in each part (O1).
3. Should the `.sha256` files go to `/inbound` with the parts, as R5 assumes, or to another directory (O2)?
4. The name `<export name>.part01` makes the part `<partner id>-<run date>.csv.part01`, since the export name ends in `.csv`. Is that what you want?

This change touches only `docs/adr/`, which no layer maps, so it owes no `Implements` or `Defers` trailers. I added no Confirmation section, because no check exists yet.
