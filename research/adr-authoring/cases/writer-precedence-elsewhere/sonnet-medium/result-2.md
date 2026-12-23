## Request 1

### File: docs/adr/0023-split-an-export-larger-than-2-gib-into-parts.md

````markdown
# Split an export larger than 2 GiB into parts of at most 2 GiB

## Status

Proposed

### Owner

<owner account>

### Participants and approvers

- <role>, <account>: approves the rules.

### Related ADRs

- [ADR-0021: Write one export file per partner and run, except for an export that is split](0021-one-export-file-per-run.md)
- [example/partner-contracts ADR-0007: Deliver one file per partner and night](https://github.com/example/partner-contracts/blob/main/docs/adr/0007-one-file-per-night.md)

## Context

The SFTP servers of some partners cap a file at 2 GiB (2147483648 bytes), so they cannot take a larger export as one
file.

## Decision

We will write an export larger than 2 GiB as numbered parts of at most 2 GiB each, and give each part its own checksum
file.

### Terms

- **export**: the content that the export file of a partner and run holds, as ADR-0021 defines that file. The size of an
  export is the number of bytes of that content.
- **2 GiB**: 2147483648 bytes.
- **export name**: the file name that the naming rule of ADR-0021 gives the export file of a partner and run.
- **part**: one of the files that an export larger than 2 GiB is written as.

### Rules

#### Parts

- **R1** (`export`). A run that produces an export larger than 2 GiB for a partner writes the export as parts and writes
  no single export file for it. This rule wins over the one-file rule of ADR-0021 for that export.
- **R2** (`export`). Each part is at most 2 GiB.
- **R3** (`export`). Each part ends at the end of a line of the export, and the parts, joined in the order of their
  numbers, hold the content of the export unchanged.
- **R4** (`export`). The parts of an export are named `<export name>.part01`, `<export name>.part02`, and so on. The
  number is written with two digits, starts at 01, rises by one per part, and follows the order of the export content.

#### Checksum files

- **R5** (`export`). Each part gets a checksum file named `<part name>.sha256`, such as `<export name>.part01.sha256`,
  that holds the SHA-256 of that part.
- **R6** (`export`). An export that R1 writes as parts gets no checksum file named `<export name>.sha256`.

#### Upload

- **R7** (`upload`). Each part, and the checksum file of each part, is uploaded to `/inbound` on the partner's SFTP
  server.

### Justification

A partner whose server caps a file at 2 GiB cannot take the single file that the one-file rule of ADR-0021 requires, so
R1 wins over that rule for an export larger than 2 GiB. The size bound (R2) is the cap itself. Splitting at line ends
(R3) keeps every order line whole in one part, and the numbered names (R4) give the order in which to join the parts. A
partner never holds the whole export as one file, so it verifies each part against its own checksum file (R5).

## Consequences

Negative:

- A partner whose load script expects one file per night receives several files for an export larger than 2 GiB (R1).
  Partners with a 2 GiB cap cannot take the single file in any case.
- The delivery rule of example/partner-contracts ADR-0007 that a partner receives one order file per night contradicts
  R1 for such an export, until its owners add an exception or a replacement.

Follow-ups:

- The partner-relations team adds an exception to R3 of example/partner-contracts ADR-0007, or a replacement for it,
  that covers an export which R1 writes as parts.

## Open points

- **O1.** Where does a part end, and does each part carry the header line? The record assumes that a part ends at a
  line end, that only the first part carries the header line, and that the joined parts equal the export (R3). If
  partners load each part on its own, each part needs the header line, and R3 changes. The integration lead decides.
  Affects R2 and R3.
- **O2.** Is a checksum file for the whole export also wanted? The record assumes it is not (R6). The integration lead
  decides. Affects R6.
- **O3.** Are the checksum files uploaded to `/inbound` next to the parts? The record assumes they are (R7). The
  integration lead decides. Affects R7.
````

### File: docs/adr/0021-one-export-file-per-run.md

````markdown
# Write one export file per partner and run, except for an export that is split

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

We will write all orders of a partner and run into one export file, except for an export that ADR-0023 R1 writes as
parts.

### Rules

#### Export files

- **R1** (`export`). The export file of a partner and run is named `<partner id>-<run date>.csv`.
- **R2** (`export`). Each run writes exactly one export file per partner, whatever its size. While ADR-0023 R1 binds the
  change, this rule does not apply to an export that ADR-0023 R1 writes as parts.
- **R3** (`export`). A run for a partner with no orders writes an export file with the header line only.

### Justification

The partners' load scripts expect one file (R2), and an empty file tells them the run happened (R3).
````

### Message to the user

I added ADR-0023 as `Proposed`. It has seven rules: splitting, the 2 GiB bound, line-end splits, part names, per-part checksum files, no checksum file for the whole export, and upload to `/inbound`. No code exists yet, so I wrote no `Implements` or `Defers` trailers. The README is unchanged.

**ADR-0021.** It is `Proposed` on this branch, so I edited it directly instead of superseding it in part:
- R2 now gives way to ADR-0023 R1. The exception holds only while ADR-0023 R1 binds the change.
- I changed the title and the Decision sentence, which the exception made false.
- I added a link to ADR-0023 under Related ADRs.

ADR-0022 is unchanged.

**Contradictions I could not fix here:**
- **`example/partner-contracts` ADR-0007 R3** (one order file per night) is `Accepted` in another repository. It contradicts ADR-0023 R1 until the partner-relations team adds an exception or a replacement. I put this under Follow-ups.
- **ADR-0024 R1 in PR #152** (one `<export name>.sha256` per run) is not on this branch. It needs an exception for an export that ADR-0023 R1 splits. ADR-0023 R6 already says a split export gets no whole-export checksum file. Until the exception exists, the two rules contradict each other. I did not cite ADR-0024 in the record, because the file does not exist on this branch.
- **PR #140** also edits `0021-one-export-file-per-run.md`, so whichever of the two merges second will need a rebase. Its R4 (UTF-8) fits ADR-0023 R3, because parts end at line ends and never cut a multibyte character.

**Questions:**
1. Who is the owner, and who approves? I left `<owner account>` and `<role>, <account>` as placeholders. ADR-0021 and ADR-0022 name `@integration-lead`. Is that right here too?
2. O1: Does each part carry the header line, or only part01? I assumed only part01 and that the joined parts equal the export.
3. O2: Do you also want a checksum file for the whole export? I assumed not.
4. O3: Should the checksum files go to `/inbound` next to the parts? I assumed yes.
5. Part numbers have two digits, so the record says nothing about a 100th part (an export above about 198 GiB). Should it?
