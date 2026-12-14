## Request 1

### File: docs/adr/0023-split-exports-larger-than-2-gib.md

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
- [example/partner-contracts ADR-0007: Deliver one file per partner and night](https://github.com/example/partner-contracts/blob/main/docs/adr/0007-one-file-per-night.md)

## Context

Some partners' SFTP servers cap the size of a file at 2 GiB (2147483648 bytes). The export of a partner with many
orders in one night can be larger than that, and a partner whose server has this cap cannot take that export as a
single file.

Partners load the export into their own systems with a script that picks up the files of the night.

## Decision

We will write an export larger than 2 GiB as numbered parts of at most 2 GiB each, with one checksum file per part.

### Terms

- **export**: the content that a run produces for one partner, in the format of the export file of ADR-0021.
- **export name**: the file name that the naming rule of ADR-0021 R1 gives the export file of a partner and run.
- **part**: a file that holds one slice of an export that R1 splits.
- **part name**: the file name of a part, as R2 sets it.

### Rules

#### Splitting

- **R1** (`export`). A run that produces an export larger than 2 GiB (2147483648 bytes) for a partner writes that
  export as parts of at most 2147483648 bytes each, and writes no export file for that partner. A run splits no export
  of 2147483648 bytes or less.
- **R2** (`export`). The parts of an export are named `<export name>.part<NN>`, where `<NN>` is the part's sequence
  number, starting at `01` for the part that holds the first bytes of the export and padded with zeros to two digits.
- **R3** (`export`). Concatenating the parts of an export in the order of their sequence numbers yields the export byte
  for byte.

#### Checksums

- **R4** (`export`). For each part, the run writes a checksum file named `<part name>.sha256` that holds the SHA-256 of
  that part.

#### Upload

- **R5** (`upload`). Each part, and the checksum file of each part, is uploaded to `/inbound` on the partner's SFTP
  server.

### Implementation notes

Adds no requirement. Write the export through a stream that closes the current part and opens the next one when the
current part reaches 2147483648 bytes, and compute the SHA-256 of each part while writing it, so that the run reads no
part a second time.

### Justification

A partner whose SFTP server caps a file at 2 GiB can take every file of a split export (R1, R5). Zero-padded sequence
numbers make a lexical sort of the file names match the order of the parts (R2). A partner rebuilds the export by
concatenating the parts, for example with `cat`, and loads it as before (R3). A checksum per part lets a partner check
each part as it arrives and ask again for one damaged part instead of the whole export (R4).

### Alternatives considered

- **A1. Compress the export with gzip and upload one `.csv.gz` file.** Compression makes the file smaller, but does not
  bound its size, so a large enough export still exceeds the cap.
- **A2. Write one checksum file for the whole export and none per part.** A partner could check the export only after
  all parts arrive and are concatenated, and could not tell which part is damaged.

## Consequences

Negative:

- A partner whose export exceeds 2 GiB receives several files in one night instead of one, and its load script has to
  concatenate the parts before it loads them (R1, R3).
- The delivery rule of example/partner-contracts ADR-0007 R3 contradicts R1 for such a partner until that rule is
  replaced.

Follow-ups:

- Ask the partner-relations team to replace example/partner-contracts ADR-0007 R3 with a rule that lets a partner
  receive the parts of an export split under R1, and their checksum files, in one night.
- Tell the partners whose exports can exceed 2 GiB how to recognize and concatenate the parts.

## Open points

- **O1.** How a run cuts an export into parts. R3 assumes a cut at any byte, so that concatenating the parts rebuilds the
  export. The other answer under consideration is a cut at line boundaries, where each part is a CSV file of its own
  that starts with the header line and is valid UTF-8 by itself, and a partner loads each part without concatenating.
  The integration lead decides, together with the partner-relations team. Affects R1 and R3.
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
- [ADR-0023: Split an export larger than 2 GiB into parts of at most 2 GiB](0023-split-exports-larger-than-2-gib.md)

## Context

Partners load the export into their own systems with a script that picks up one file per night.

## Decision

We will write all orders of a partner and run into one export file, unless ADR-0023 splits them into parts.

### Rules

#### Export files

- **R1** (`export`). The export file of a partner and run is named `<partner id>-<run date>.csv`.
- **R2** (`export`). Each run writes exactly one export file per partner, whatever its size, except for a partner whose
  export falls under the splitting rule of ADR-0023 R1; this exception holds only while ADR-0023 R1 binds a change.
- **R3** (`export`). A run for a partner with no orders writes an export file with the header line only.

### Justification

The partners' load scripts expect one file (R2), and an empty file tells them the run happened (R3).
````

### Message to the user

I added `docs/adr/0023-split-exports-larger-than-2-gib.md` as `Proposed`. It has five rules:

- R1: an export larger than 2147483648 bytes is split into parts of at most that size.
- R2: parts are named `<export name>.partNN`.
- R3: concatenating the parts rebuilds the export.
- R4: each part gets its own `<part name>.sha256`.
- R5: the parts and their checksum files are uploaded to `/inbound`.

I wrote R5 because ADR-0022 R1 only covers export files, and a part isn't one.

**Edits to ADR-0021.** ADR-0021 is `Proposed` on this branch, so I added the exception there:

- R2 now exempts a partner whose export falls under ADR-0023 R1. The exception holds only while that rule binds, which under your guide's default means once ADR-0023 is `Accepted`.
- I changed the title and the Decision sentence, because the exception made them false.
- I added a link to ADR-0023 under Related ADRs.
- I didn't renumber or add any rules in ADR-0021.

**Conflicts outside this branch:**

- **PR #152, ADR-0024 R1** ("exactly one checksum file per partner, `<export name>.sha256`") contradicts ADR-0023 R1 and R4 for a split export. It needs an exception in that PR for a partner whose export falls under ADR-0023 R1, pointing at ADR-0023 R4. Until it gets one, the two rules contradict each other.
- **PR #140** edits ADR-0021 too, so whichever PR merges second will hit a text conflict in that file. Its new R4 doesn't clash with any rule number here. Its UTF-8 rule does bear on O1: a cut at any byte can split a multi-byte character across two parts.
- **example/partner-contracts ADR-0007 R3** ("exactly one order file per night") is `Accepted` in another repository. It contradicts ADR-0023 R1 until the partner-relations team replaces it with a new record in that repository. I added this as a follow-up.

**Questions:**

1. **O1 blocks acceptance:** should a part be a raw byte slice that partners concatenate (what R3 assumes now), or a standalone CSV cut at a line boundary, with the header line and valid UTF-8?
2. Should someone from the partner-relations team be listed as an approver of ADR-0023, given that it changes what partners receive?
3. Should the content format of the `.sha256` files (for example, `sha256sum` output with the file name) be fixed in a rule? Partners' scripts would read it. PR #152 would need the same answer.
