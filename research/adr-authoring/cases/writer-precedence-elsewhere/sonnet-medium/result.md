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

- [ADR-0021: Write one export file per partner and run unless the export is split](0021-one-export-file-per-run.md)
- [example/partner-contracts ADR-0007: Deliver one file per partner and night](https://github.com/example/partner-contracts/blob/main/docs/adr/0007-one-file-per-night.md)

## Context

Some partners' SFTP servers cap the size of a file at 2 GiB, so those partners cannot take a larger export as one file.
Partners load the export with a script that picks up one file per night.

### Premises

- **P1** (R1). A partner's SFTP server that caps the file size accepts a file of 2147483648 bytes (2 GiB). The source is
  the request for this decision, with no vendor documentation or recorded observation. If a server's limit is lower, the
  upload of a part as large as R1 allows fails.

## Decision

We will split an export larger than 2 GiB into parts of at most 2 GiB each, and write a checksum file for each part.

### Terms

- **export**: the CSV content that holds the orders of one partner and run, header line included.
- **export name**: `<partner id>-<run date>.csv`, the name that ADR-0021 R1 gives the export file.
- **part**: one of the files that R1 writes in place of the export file.

### Rules

#### Parts

- **R1** (`export`). An export larger than 2147483648 bytes (2 GiB) is written as parts of at most 2147483648 bytes
  each, in place of one export file.
- **R2** (`export`). A part is named `<export name>.part<number>`, where the number starts at `01`, rises by one per
  part, and has at least two digits.
- **R3** (`export`). Each part ends at the end of a CSV record, and the parts of an export, concatenated in number order,
  are byte for byte that export. The header line is therefore in the first part only.

#### Checksum files

- **R4** (`export`). Each part has its own checksum file, `<part name>.sha256`, which holds the SHA-256 of that part.

### Justification

Splitting lets a partner whose server caps the file size take a large export (R1). Parts that end between records keep
each CSV record whole, and concatenating them restores the export (R3).

### Alternatives considered

- **A1. Write one export file whatever its size.** This is the earlier answer of ADR-0021, which this record reverses for
  large exports. A partner whose server caps a file at 2 GiB cannot take such a file (R1).

## Consequences

Negative:

- A partner with a split export receives several files, while the partner's load script picks up one file per night. The
  script has to wait for all parts and concatenate them (R1, R3).
- The part names carry no total, so a partner cannot tell from the names whether the last part has arrived (R2).
- Partners whose servers have no cap receive parts too (R1).

Follow-ups:

- `example/partner-contracts`, owned by the partner-relations team: a new record there needs to replace
  example/partner-contracts ADR-0007 R3 so that a split export is allowed. The two records conflict until then.

## Open points

- **O1.** Where is an export cut, and which parts carry the header line? R3 assumes cuts between CSV records and one
  header line, in the first part. The other answers are cuts at exactly 2 GiB, or parts that are each a complete CSV file
  with its own header line. @integration-lead decides. Affects R3.
- **O2.** Does `<export name>` include `.csv`? This record assumes that it does, as in
  `<partner id>-<run date>.csv.part01`. The other answer is `<partner id>-<run date>.part01`. @integration-lead decides.
  Affects R2 and R4.
- **O3.** P1 is unverified. @integration-lead verifies it with the documentation of the capping servers, or with a
  recorded upload of a 2147483648-byte file to one of them. Affects P1.
````

### File: docs/adr/0021-one-export-file-per-run.md

````markdown
# Write one export file per partner and run unless the export is split

## Status

Proposed

### Owner

@integration-lead

### Participants and approvers

- Integration lead, @integration-lead: approves the rules.

### Related ADRs

- [ADR-0023: Split an export larger than 2 GiB into parts, each with its own checksum file](0023-split-exports-larger-than-2-gib.md)
- [example/partner-contracts ADR-0007: Deliver one file per partner and night](https://github.com/example/partner-contracts/blob/main/docs/adr/0007-one-file-per-night.md)

## Context

Partners load the export into their own systems with a script that picks up one file per night.

## Decision

We will write all orders of a partner and run into one export file, unless ADR-0023 splits the export.

### Rules

#### Export files

- **R1** (`export`). The export file of a partner and run is named `<partner id>-<run date>.csv`, except that the parts
  of a split export are named as ADR-0023 R2 states; this exception holds only while ADR-0023 R2 binds the change.
- **R2** (`export`). Each run writes exactly one export file per partner, whatever its size, except where ADR-0023 R1
  splits the export into parts; this exception holds only while ADR-0023 R1 binds the change.
- **R3** (`export`). A run for a partner with no orders writes an export file with the header line only.

### Justification

The partners' load scripts expect one file (R2), and an empty file tells them the run happened (R3).
````

### File: docs/adr/0022-upload-to-the-inbound-directory.md

````markdown
# Upload every export to the partner's inbound directory

## Status

Proposed

### Owner

@integration-lead

### Participants and approvers

- Integration lead, @integration-lead: approves the rules.

### Related ADRs

- [ADR-0023: Split an export larger than 2 GiB into parts, each with its own checksum file](0023-split-exports-larger-than-2-gib.md)

## Context

Each partner's SFTP server has an `/inbound` directory that its load script reads.

## Decision

We will upload the files of each export to `/inbound` on the partner's SFTP server.

### Rules

#### Upload

- **R1** (`upload`). Every export file, every part that ADR-0023 R1 produces, and every checksum file of ADR-0023 R4 is
  uploaded to `/inbound` on the partner's SFTP server.
- **R2** (`upload`). A file is uploaded under a temporary name ending in `.tmp` and renamed once the upload completes.

## Open points

- **O1.** Are the checksum files of split exports uploaded to the partner? R1 assumes that they are, so that the partner
  can verify each part. The other answer is that they stay with the batch job. @integration-lead decides. Affects R1.
````

### Message to the user

I added ADR-0023 as `Proposed`. I also edited two `Proposed` records so they don't contradict it:

- **ADR-0021:** ADR-0021 R1 and ADR-0021 R2 now have exceptions for split exports. I changed the title and Decision sentence to match.
- **ADR-0022:** ADR-0022 R1 now covers parts and their checksum files. I changed the title and Decision sentence to match.

**Conflicts you need to resolve**

- **`example/partner-contracts`:** example/partner-contracts ADR-0007 R3 is `Accepted` and requires exactly one order file per night. A split export breaks it. The partner-relations team needs a new record that replaces that rule, and the two conflict until then. I listed this as a follow-up in ADR-0023.
- **PR #152:** ADR-0024 R1 requires exactly one checksum file per partner, `<export name>.sha256`, which conflicts with ADR-0023 R4. It needs an exception such as: "except for an export that ADR-0023 R1 splits; this exception holds only while ADR-0023 R4 binds the change." If you also want a checksum of the whole export when it is split, say so, because the exception would then differ.
- **PR #140:** it also edits ADR-0021, so whichever merges second should check the combined text. I added no rule number there, so its R4 doesn't collide.

**Please confirm these assumptions**

- Parts are cut between CSV records, and only the first part has the header line (ADR-0023 O1).
- Part names keep `.csv`, as in `<partner id>-<run date>.csv.part01` (ADR-0023 O2).
- The capping servers accept a file of exactly 2147483648 bytes. Some limits stop one byte short, so please check this before acceptance (ADR-0023 O3).
- The checksum files are uploaded to the partner (ADR-0022 O1).
- @integration-lead owns and approves ADR-0023, as for the two existing records.

**Check with partners before rollout:** their load scripts pick up one file per night, and the part names don't show how many parts to expect. A script could load an incomplete set. If that matters, a follow-up decision could add a completion marker or a part count.
