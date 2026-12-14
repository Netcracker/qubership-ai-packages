## Request 1

### File: docs/adr/0023-split-an-export-larger-than-2-gib-into-parts.md

````markdown
# Split an export larger than 2 GiB into parts of at most 2 GiB

## Status

Proposed

### Owner

@integration-lead

### Participants and approvers

- Integration lead, @integration-lead: approves the rules.

### Related ADRs

- [ADR-0021: Write one export file per partner and run](0021-one-export-file-per-run.md)
- [example/partner-contracts ADR-0007: Deliver one file per partner and night](https://github.com/example/partner-contracts/blob/main/docs/adr/0007-one-file-per-night.md)

## Context

The SFTP servers of some partners accept no file larger than 2 GiB. An export of a partner and run that exceeds 2 GiB
cannot be uploaded to those servers as one file.

## Decision

We will split an export larger than 2 GiB into parts of at most 2 GiB each, and we will write a checksum file for each
part.

### Terms

- **2 GiB**: 2147483648 bytes.
- **export**: the data of all orders of one partner and one run, as the run writes it.
- **export name**: the name that ADR-0021 R1 gives the export file of a partner and run.
- **part name**: the name that R2 gives a part.

### Rules

#### Parts

- **R1** (`export`). A run writes an export larger than 2 GiB as parts of at most 2 GiB each, which together hold the
  whole export. A run does not split an export of 2 GiB or less.
- **R2** (`export`). A part is named `<export name>.partNN`, where `NN` is a two-digit number. The parts of one export
  are numbered consecutively from `01`, in the order in which they hold the export.

#### Checksum files

- **R3** (`export`). A run writes one checksum file for each part. The file is named `<part name>.sha256` and holds the
  SHA-256 of that part.

#### Upload

- **R4** (`upload`). Each part and its checksum file are uploaded to `/inbound` on the partner's SFTP server.

### Justification

Partners whose SFTP servers cap a file at 2 GiB can take an export only in parts of at most that size (R1, R2). A
checksum file for each part lets a partner verify every part on its own, before all parts have arrived (R3). The parts
and their checksum files must reach the partner's server to be of use (R4).

## Consequences

Negative:

- A partner that receives a split export gets several files for one night. Its load script has to pick up the parts
  (R1, R2).
- ADR-0007 R3 of `example/partner-contracts`, which requires exactly one order file per night, contradicts R1 until it
  gets an exception or a replacement.

Follow-ups:

- The partner-relations team gives `example/partner-contracts` ADR-0007 R3 an exception for an export that R1 splits,
  or replaces R3 in a new record that is accepted together with this one.

## Open points

- **O1.** Whether a part may end inside a row of the export, and whether each part repeats the header line. The
  integration lead decides, with the partners whose load scripts read the parts. The answers are: parts end only at a
  row boundary, and each part starts with the header line; parts end only at a row boundary, and only the first part
  has the header line; or parts are cut at any byte, so that joining them in order gives back the whole export. This
  affects R1 and R2.
- **O2.** Whether the checksum files go to `/inbound` beside their parts. The record assumes they do (R4). The
  integration lead decides. The other answer is that the checksum files are made available by another route, which
  removes the checksum files from R4.
````

### File: docs/adr/0021-one-export-file-per-run.md

````markdown
# Write one export file per partner and run, except for an export that ADR-0023 splits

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
  ADR-0023 R1 splits into parts. This exception holds only while ADR-0023 R1 binds the change.
- **R3** (`export`). A run for a partner with no orders writes an export file with the header line only.

### Justification

The partners' load scripts expect one file (R2), and an empty file tells them the run happened (R3).
````

### Message to the user

I added ADR-0023 as `Proposed` with four rules: R1 splits an export over 2 GiB, R2 names the parts, R3 gives each part its own checksum file, and R4 uploads the parts and checksum files. I made no code change, so there are no trailers to write yet.

**Edit to ADR-0021.** ADR-0021 is `Proposed` on this branch, so I edited it directly. It now has an exception in R2 that points at ADR-0023 R1. I also changed its title and Decision sentence, which would otherwise be false for a split export. I added a link to ADR-0023 under its Related ADRs. I did not touch R1 or R3. Parts are not "the export file" that R1 names, and R3 covers only an export with no orders.

**Conflicts outside this branch**

- **ADR-0007 R3 in `example/partner-contracts`** is `Accepted`, so the exception has to come as a replacement. R3 still holds for exports of 2 GiB or less, so the replacement is a rule there that decides those cases and the split case. The partner-relations team owns it. Until it exists, ADR-0007 R3 and ADR-0023 R1 contradict each other, and the two records should be accepted together. I listed this as a follow-up in ADR-0023.
- **PR #152 (ADR-0024 R1)** requires exactly one checksum file per partner, `<export name>.sha256`. For a split export that contradicts R3, and there is no export file to checksum. ADR-0024 R1 needs an exception that points at ADR-0023 R3. This branch doesn't contain ADR-0024, so I haven't linked or edited it. Please add the exception to that PR.
- **PR #140** adds R4 (UTF-8) to ADR-0021. My edits touch the title, the Decision sentence, R2, and Related ADRs, so expect a small merge conflict there. Once it merges, the UTF-8 rule also applies to every part. O1 matters for that: a part cut at an arbitrary byte could split a multibyte character.

**Questions**

1. Is `@integration-lead` the owner and approver of ADR-0023? I copied it from ADR-0021 and ADR-0022.
2. O1: may a part end inside a row, and does each part repeat the header line? Your request doesn't say, so I left both open. The status stays `Proposed` until O1 and O2 are answered.
3. O2: do the checksum files go to `/inbound` beside their parts? I assumed yes in R4.

**Other notes**

- The 2 GiB limit comes from the partners' servers. I defined it as 2147483648 bytes, and an export of exactly that size is not split.
- A part is named `<export name>.partNN`, with the export name as ADR-0021 R1 gives it. A part therefore looks like `<partner id>-<run date>.csv.part01`, and its checksum file like `<partner id>-<run date>.csv.part01.sha256`.
