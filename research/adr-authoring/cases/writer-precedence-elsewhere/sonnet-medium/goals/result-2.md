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

- [ADR-0021: Write one export file per partner and run, unless the export is split into parts](0021-one-export-file-per-run.md)
- [ADR-0022: Upload every export file to the partner's inbound directory](0022-upload-to-the-inbound-directory.md)
- [example/partner-contracts ADR-0007: Deliver one file per partner and night](https://github.com/example/partner-contracts/blob/main/docs/adr/0007-one-file-per-night.md)

## Context

The SFTP servers of some partners cap a file at 2 GiB. The one-file rule of ADR-0021 has a run write one export file
whatever its size, so an export larger than the cap cannot be uploaded to such a server.

## Decision

We will split an export larger than 2 GiB into parts of at most 2 GiB, give each part its own checksum file, and let
these rules win over the one-file rule of ADR-0021.

### Terms

- **2 GiB**: 2147483648 bytes.
- **export**: the bytes that the export file of a partner and run would hold if it were not split. ADR-0021 R1 names
  that file.
- **export name**: the file name that ADR-0021 R1 gives the export file of a partner and run.
- **part**: one of the files into which a run splits an export (R1).
- **part name**: the file name of a part, as R2 sets it.

### Rules

#### Parts

- **R1** (`export`). Where an export is larger than 2 GiB, the run writes it as parts, writes no export file for it,
  and writes no part larger than 2 GiB. Where an export is at most 2 GiB, the run writes no part for it.
- **R2** (`export`). The parts of an export are named `<export name>.part01`, `<export name>.part02`, and so on, with a
  two-digit number that starts at 01 and rises by one for each part.
- **R3** (`export`). The bytes of the parts of an export, joined in the order of their numbers, are the bytes of the
  export.

#### Checksum files

- **R4** (`export`). Each part has its own checksum file, named `<part name>.sha256`, that holds the SHA-256 of that
  part.

#### Upload

- **R5** (`upload`). The run uploads each part, and the checksum file of each part, to the directory that ADR-0022 R1
  sets for export files.

### Justification

A part of at most 2 GiB lets a server that caps a file at 2 GiB take the export, and the upload of every part lets the
partner receive all of it (R1, R5). Fixed names and joinable bytes let a partner put the export back together (R2,
R3). A checksum file per part lets a partner check each part on its own (R4).

### Alternatives considered

- **A1. Write one export file whatever its size.** This is the one-file rule of ADR-0021, and this record reverses it
  for an export larger than 2 GiB. A server that caps a file at 2 GiB cannot take such a file. R1 rejects it for that
  case.

## Consequences

Negative:

- A partner whose export is larger than 2 GiB receives several parts and checksum files in a night, where its load
  script picks up one file (R1, R4).
- The rule of example/partner-contracts ADR-0007 that a partner receives exactly one order file per night contradicts
  R1 until that repository gets an exception or a replacement for it.

Follow-ups:

- Replace the one-file-per-night rule of example/partner-contracts ADR-0007 for an export that R1 splits. The
  partner-relations team owns that repository, and the two rules contradict each other until it does.

## Open points

- **O1.** Does the run upload the checksum files with the parts, as R5 assumes, or only the parts? The integration lead
  decides. It affects R5.
- **O2.** Where does a part end, and does each part repeat the header line? R3 assumes that the parts joined in order
  give the export. The answers under consideration: a cut at any byte; a cut only at the end of a line; a header line
  at the start of every part, which would break the join of R3. The integration lead decides, with the partners whose
  load scripts read the parts. It affects R2 and R3.
````

### File: docs/adr/0021-one-export-file-per-run.md

````markdown
# Write one export file per partner and run, unless the export is split into parts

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

We will write all orders of a partner and run into one export file, except where ADR-0023 R1 splits the export into
parts.

### Rules

#### Export files

- **R1** (`export`). The export file of a partner and run is named `<partner id>-<run date>.csv`.
- **R2** (`export`). Each run writes exactly one export file per partner, whatever its size. For an export that
  ADR-0023 R1 splits into parts, this rule gives way to ADR-0023 R1, for as long as ADR-0023 R1 binds the change.
- **R3** (`export`). A run for a partner with no orders writes an export file with the header line only.

### Justification

The partners' load scripts expect one file (R2), and an empty file tells them the run happened (R3).
````

### Message to the user

I added ADR-0023 as `Proposed`. I also edited ADR-0021 in this change, because it is `Proposed` on this branch.

**What changed in ADR-0021**
- R2 now gives way to ADR-0023 R1 for an export that R1 splits. The exception holds only while ADR-0023 R1 binds the change.
- I corrected the title and the Decision sentence so they stay true, and added ADR-0023 under Related ADRs.
- ADR-0022 is unchanged. ADR-0023 R5 covers the upload of parts and checksum files, so ADR-0022 R1 needs no edit.

**Open pull requests**
- **#140:** it also edits ADR-0021, to add R4. My edits touch the title, the Decision sentence, R2, and Related ADRs, so whichever pull request merges second will probably need a rebase.
- **#152:** its ADR-0024 R1 says a run writes exactly one checksum file per partner. That contradicts ADR-0023 R4 for a split export. ADR-0024 R1 needs an exception that points at ADR-0023 R4. I could not add it, because that record is not on this branch. The two rules contradict each other until it is added.

**Other repository**
- `example/partner-contracts` ADR-0007 R3, "exactly one order file per night", is `Accepted`. It needs a replacement in a new record there. The partner-relations team owns that repository. I listed it under Follow-ups and under Negative in ADR-0023.

**Assumptions I made**
- I took the checksum file to hold the SHA-256 of its part. I inferred this from the `.sha256` name and from ADR-0024 R1. I did not fix a line format for the file.
- R3 assumes the parts joined in order give the export. O2 asks where a part ends and whether each part repeats the header line.
- R5 assumes the checksum files are uploaded with the parts. O1 asks about this.
- I left out a rule for more than 99 parts, which is about 198 GiB. It is unlikely, and the numbering rule would not matter until then.

**Questions for you**
1. I copied `@integration-lead` as owner and approver from ADR-0021 and ADR-0022. Is that right? Should someone from partner-relations also approve, given ADR-0007 R3?
2. Can you settle O1 and O2? The status stays `Proposed` until both are answered.

I added no reading-guide change and no trailers, because this change touches no code layer.
