## Request 1

### File: docs/adr/0023-split-exports-larger-than-2-gib.md

````markdown
# Split an export larger than 2 GiB into parts, each with its own checksum file

## Status

Proposed

### Owner

@integration-lead

### Participants and approvers

- Integration lead, @integration-lead: approves the rules.

### Related ADRs

- [ADR-0021: Write one export file per partner and run, split into parts when it is too large](0021-one-export-file-per-run.md)
- [ADR-0022: Upload every export file to the partner's inbound directory](0022-upload-to-the-inbound-directory.md)
- [example/partner-contracts ADR-0007: Deliver one file per partner and night](https://github.com/example/partner-contracts/blob/main/docs/adr/0007-one-file-per-night.md)

## Context

Some partners' SFTP servers cap a file at 2 GiB, so they cannot take a larger export as one file. Partners load the
export into their own systems with a script that picks up one file per night.

## Decision

We will split an export larger than 2 GiB into parts of at most 2 GiB each, and write a checksum file for each part.

### Terms

- **export**: the CSV content that the job produces for one partner and run, header line included, before any split.
- **export name**: the file name that ADR-0021 R1 gives the export of a partner and run.
- **part**: an export file that holds one piece of a split export.

### Rules

#### Parts

- **R1** (`export`). An export larger than 2 GiB (2147483648 bytes) is written as parts instead of one export file, and
  each part is at most 2 GiB (2147483648 bytes).
- **R2** (`export`). The parts of an export are named `<export name>.part01`, `<export name>.part02`, and so on,
  numbered in the order of their content.
- **R3** (`export`). Each part of an export ends after a complete CSV record, and the parts joined in number order are
  byte for byte the export.

#### Checksum files

- **R4** (`export`). Each part has its own checksum file, `<part name>.sha256`, which holds the SHA-256 of that part.

### Justification

Parts of at most 2 GiB fit under the cap of the partners' SFTP servers (R1). Numbered names give a partner the order of
the parts (R2), and joining them restores the export (R3). A checksum file per part lets a partner verify each file as
it arrives (R4).

### Alternatives considered

- **A1. Write one export file, whatever its size.** This was the earlier answer of ADR-0021. A partner whose SFTP server
  caps a file at 2 GiB cannot take a larger export that way. Rejected by R1.

## Consequences

Positive:

- A partner whose SFTP server caps a file at 2 GiB can receive an export of more than 2 GiB.

Negative:

- A partner's load script has to handle several files for one night and join them before it reads the CSV content. Only
  the first part starts with the header line (R3).
- The split applies to every partner, including those whose SFTP server has no cap (R1).
- The part names do not say how many parts there are (R2). A load script that runs during the upload can find only some
  of them.

Follow-ups:

- The partner-relations team replaces example/partner-contracts ADR-0007 R3 in a new record, which is accepted together
  with this one. The replacement covers the exports that are not split too.
- Partners that can receive an export of more than 2 GiB change their load scripts to handle parts.

## Open points

- **O1.** Where is an export cut, and which parts carry the header line? R3 assumes a cut after a complete CSV record
  and one header line, in the first part. The alternatives are to repeat the header line in every part, so that each
  part loads on its own, or to cut at any byte. @integration-lead decides. Affects R3.
- **O2.** Does the export name keep its extension in a part name? R2 and R4 assume that it does, as in
  `<partner id>-<run date>.csv.part01`. The alternative is `<partner id>-<run date>.part01`. @integration-lead decides.
  Affects R2 and R4.
- **O3.** Are the checksum files of the parts uploaded to the partner's SFTP server? The answers under consideration are
  to upload them to `/inbound`, to upload them to another directory, or to keep them off the server. ADR-0022 R1 covers
  export files, which include the parts but not their checksum files. @integration-lead decides. Affects no rule of this
  record.
````

### File: docs/adr/0021-one-export-file-per-run.md

````markdown
# Write one export file per partner and run, split into parts when it is too large

## Status

Proposed

### Owner

@integration-lead

### Participants and approvers

- Integration lead, @integration-lead: approves the rules.

### Related ADRs

- [example/partner-contracts ADR-0007: Deliver one file per partner and night](https://github.com/example/partner-contracts/blob/main/docs/adr/0007-one-file-per-night.md)
- [ADR-0023: Split an export larger than 2 GiB into parts, each with its own checksum file](0023-split-exports-larger-than-2-gib.md)

## Context

Partners load the export into their own systems with a script that picks up one file per night.

## Decision

We will write all orders of a partner and run into one export file, and split an export that is too large for one file
as ADR-0023 decides.

### Rules

#### Export files

- **R1** (`export`). The export file of a partner and run is named `<partner id>-<run date>.csv`. While ADR-0023 R2
  binds a change, the parts of a split export are named as ADR-0023 R2 requires instead.
- **R2** (`export`). Each run writes exactly one export file per partner, whatever its size. While ADR-0023 R1 binds a
  change, an export that ADR-0023 R1 splits is written as parts instead.
- **R3** (`export`). A run for a partner with no orders writes an export file with the header line only.

### Justification

The partners' load scripts expect one file (R2), and an empty file tells them the run happened (R3).
````

### Message to the user

I added ADR-0023 as `Proposed`. I also edited ADR-0021, which is still `Proposed`:

- **Exceptions:** ADR-0021 R1 (file name) now gives way to ADR-0023 R2, and ADR-0021 R2 (one file) gives way to ADR-0023 R1.
- **Wording and links:** I changed its title and Decision sentence to match, and linked ADR-0023.

**Contradictions I could not fix from this branch**

- **example/partner-contracts ADR-0007 R3** promises exactly one order file per night, and it is `Accepted`. Your "wins over ADR-0021" does not override it. The partner-relations team needs to replace that rule in a new record, accepted together with ADR-0023. Until then the two rules contradict each other.
- **ADR-0024 R1 in PR #152** requires exactly one checksum file per partner and run, which contradicts ADR-0023 R4. It needs an exception such as: "While ADR-0023 R4 binds a change, a split export gets the checksum files of ADR-0023 R4 instead." I read that as no extra checksum for the whole export. If you want one as well, say so.

**PR #140** also edits ADR-0021, so expect a merge conflict. Its UTF-8 rule would apply to parts too. ADR-0023 R3 cuts only between CSV records, so a split does not break a character.

**Questions for you**

1. Should parts be cut between CSV records, with the header line only in the first part (ADR-0023 O1)?
2. Should part names keep `.csv`, as in `<partner id>-<run date>.csv.part01` (ADR-0023 O2)?
3. Should the checksum files be uploaded, and to which directory (ADR-0023 O3)? The parts themselves already fall under ADR-0022 R1.
4. Is the partners' cap really 2147483648 bytes? Some "2 GiB" limits are one byte lower (2147483647), and a full-size part would then be rejected.

I set @integration-lead as owner and approver of ADR-0023, as on the two existing records.
