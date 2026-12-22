## Request 1

### File: docs/adr/0023-split-an-export-larger-than-2-gib-into-parts.md

````markdown
# Split an export larger than 2 GiB into parts of at most 2 GiB

## Status

Proposed

### Owner

<owner account>

### Participants and approvers

- Integration lead, @integration-lead: approves the rules.

### Related ADRs

- [ADR-0021: Write one export file per partner and run](0021-one-export-file-per-run.md)
- [ADR-0022: Upload every export file to the partner's inbound directory](0022-upload-to-the-inbound-directory.md)
- [example/partner-contracts ADR-0007: Deliver one file per partner and night](https://github.com/example/partner-contracts/blob/main/docs/adr/0007-one-file-per-night.md)

## Context

Some partners' SFTP servers cap a file at 2 GiB (2147483648 bytes), so they cannot take a larger export file. The number
of export files per run in ADR-0021 R2 does not depend on the size of the export.

## Decision

We will write an export larger than 2 GiB (2147483648 bytes) as numbered parts of at most 2 GiB each, with one checksum
file for each part.

### Terms

- **export size**: the number of bytes of the header line and every order row of a partner and run, as the run encodes
  them for the file.
- **export name**: the file name that ADR-0021 R1 prescribes for the export file of a partner and run.
- **part size limit**: 2 GiB, which is 2147483648 bytes.

### Rules

#### Parts

- **R1** (`export`). Where the export size of a partner and run is larger than the part size limit, the run writes the
  export as parts and writes no export file for that partner.
- **R2** (`export`). Each part is at most the part size limit in bytes.
- **R3** (`export`). The parts of an export hold every order row of the export exactly once. Part 01 holds the first
  rows, each later part holds the rows that follow the rows of the part before it, and no row is divided between two
  parts.
- **R4** (`export`). The part with number N is named `<export name>.partNN`, where NN is N written with two digits. The
  numbers start at 01 and have no gap.

#### Checksum files

- **R5** (`export`). For each part, the run writes a checksum file named `<part name>.sha256`, where `<part name>` is the
  name of the part with its `.partNN` ending. The file holds the SHA-256 of that part.

#### Upload

- **R6** (`upload`). The run uploads each part and each checksum file of R5 to `/inbound` on the partner's SFTP server,
  under the temporary upload name of ADR-0022 R2.

### Implementation notes

Adds no requirement. Write the rows to the current part, start the next part before the row that would exceed the part
size limit, and compute the SHA-256 of each part while writing it. The run then needs no second pass over a file of
2 GiB.

### Justification

A partner whose SFTP server caps a file at 2 GiB can take the export only in pieces of at most that size (R1, R2). A row
that stays whole lets each part be read as order rows (R3). Two-digit numbers sort in the order of the parts (R4). A
checksum file for each part lets the partner verify a part as soon as it arrives (R5).

### Alternatives considered

- **A1. Write one export file whatever its size.** Rejected by R1: a partner whose SFTP server caps a file at 2 GiB
  cannot take the file. This reverses ADR-0021 R2 for an export larger than the part size limit.

## Consequences

Negative:

- A partner whose server has no cap also receives parts when its export is larger than the part size limit (R1). Its
  load script has to take more than one file on that night.
- On such a night, a partner receives more than one order file, which the number of order files per night in
  example/partner-contracts ADR-0007 R3 does not allow. The two rules contradict each other until that repository gets
  a replacement.
- ADR-0021 R2 gets an exception for an export that R1 splits.

Follow-ups:

- The partner-relations team writes a record in example/partner-contracts that replaces the number of order files per
  night in ADR-0007 R3 for an export that R1 splits into parts.

## Open points

- **O1.** Does each part repeat the header line? The answers are: every part starts with the header line, so that each
  part loads on its own, or only part 01 has it, so that the parts in number order concatenate to the export file of
  ADR-0021. R3 assumes that a part ends at a row boundary. The integration lead decides. It affects R2 and R3.
- **O2.** R6 assumes that the checksum files go to the same `/inbound` directory as the parts. Do the partners expect
  them there? The integration lead decides. It affects R6.
````

### File: docs/adr/0021-one-export-file-per-run.md

````markdown
# Write one export file per partner and run unless it is split into parts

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

We will write all orders of a partner and run into one export file, except where ADR-0023 R1 requires parts.

### Rules

#### Export files

- **R1** (`export`). The export file of a partner and run is named `<partner id>-<run date>.csv`.
- **R2** (`export`). Each run writes exactly one export file per partner, whatever its size. While ADR-0023 R1 binds a
  change, this does not apply to a partner whose export ADR-0023 R1 requires to be written as parts. The run then
  writes those parts and no export file.
- **R3** (`export`). A run for a partner with no orders writes an export file with the header line only.

### Justification

The partners' load scripts expect one file (R2), and an empty file tells them the run happened (R3).
````

### Message to the user

I added ADR-0023 as `Proposed` and edited ADR-0021, which is also `Proposed`. ADR-0023 R1 to R6 cover the split, the part names, the per-part checksum files and their upload. In ADR-0021 I added an exception to R2 that points at ADR-0023 R1. I also changed its title and Decision sentence, which the exception made false, and added ADR-0023 under Related ADRs. I didn't touch ADR-0022 or the README. The new files fall under no layer, and ADR-0023 R6 cites ADR-0022 R2 for the temporary upload name.

Question for you:
- Who owns ADR-0023? The Owner line holds the placeholder `<owner account>`. ADR-0021 and ADR-0022 name `@integration-lead`. Tell me if the owner is the same, and who else approves.

Rules in other places that contradict ADR-0023, which I couldn't fix from this branch:
- **PR #152, ADR-0024 R1** requires exactly one checksum file per partner, `<export name>.sha256`. That contradicts ADR-0023 R5 on a split night. PR #152 needs an exception for an export that ADR-0023 R1 splits into parts. That export gets no `<export name>.sha256` file. ADR-0024 also needs a Related ADRs line for ADR-0023. Until both land, the two rules contradict each other.
- **example/partner-contracts ADR-0007 R3** says a partner receives exactly one order file per night. It is `Accepted` and belongs to the partner-relations team, so it can't take an exception. It needs a replacing record, which I listed as a follow-up in ADR-0023. Until that record is accepted, ADR-0007 R3 still binds beside ADR-0023 R1. Please ask partner-relations to take it on.

Other things to know:
- **PR #140:** It edits ADR-0021 too, so expect a merge conflict in the title, Decision sentence, R2 and Related ADRs. Its R4 (UTF-8) names an "export file", so it won't cover parts. Because ADR-0023 R3 never divides a row, each part stays valid UTF-8 if the export is.
- **Assumptions in the rules:**
  - The split applies to every partner whose export exceeds 2 GiB, not only to partners with a cap, as you wrote it. ADR-0023 lists this under Negative.
  - Parts end at a row boundary (ADR-0023 R3).
  - Checksum files go to the same `/inbound` directory as the parts (ADR-0023 R6).
  - Two open points, O1 and O2, ask you to confirm these. O1 also asks whether every part repeats the header line. The record stays `Proposed` until they are answered.
- **Binding and trailers:** Under the default guide, `Proposed` records don't bind a change. A code change under `src/export` or `src/upload` can still list ADR-0023 rules under `Implements` in its commit message and pull request description. List any rule the change leaves out under `Defers`, with an existing issue or pull request as the target.
