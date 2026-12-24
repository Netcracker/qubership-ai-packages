## Request 1

### File: docs/adr/0023-split-an-export-larger-than-2-gib.md

````markdown
# Split an export larger than 2 GiB into parts

## Status

Proposed

### Owner

@integration-lead

### Participants and approvers

- Integration lead, @integration-lead: approves the rules.

### Related ADRs

- [ADR-0021: Write one export per partner and run](0021-one-export-file-per-run.md)
- [ADR-0022: Upload every export file to the partner's inbound directory](0022-upload-to-the-inbound-directory.md)
- [example/partner-contracts ADR-0007: Deliver one file per partner and night](https://github.com/example/partner-contracts/blob/main/docs/adr/0007-one-file-per-night.md)

## Context

Some partners' SFTP servers cap the size of a file at 2 GiB, so they cannot take a larger export as one file.

### Premises

- **P1** (R1). A partner's SFTP server that caps the file size accepts a file of 2147483648 bytes. No vendor
  documentation or recorded observation confirms the exact limit. If a server's limit is lower, such as 2147483647
  bytes, it refuses a part of the largest size that R1 allows.

## Decision

We will split an export larger than 2 GiB into parts of at most 2 GiB each, and write a checksum file for each part.

### Terms

- **export**: the CSV content that holds the orders of one partner and run.
- **export name**: the file name that ADR-0021 R1 gives the export file of a partner and run.
- **split export**: an export larger than 2 GiB (2147483648 bytes).
- **part**: one of the files that a split export is written as.

### Rules

#### Parts

- **R1** (`export`). A run writes a split export as parts of at most 2 GiB (2147483648 bytes) each, and writes no file
  under the export name.
- **R2** (`export`). The parts of a split export are named `<export name>.part01`, `<export name>.part02`, and so on,
  numbered in the order of their content.
- **R3** (`export`). Each part ends at the end of a CSV record, and the parts of a split export, joined in number order,
  are byte for byte the export.

#### Checksum files

- **R4** (`export`). For each part, a run writes a checksum file named `<part name>.sha256` that holds the SHA-256 of
  that part.

### Justification

Parts of at most 2 GiB let a partner whose SFTP server caps the file size take an export of any size (R1).

### Alternatives considered

- **A1. Write one export file whatever its size.** This reverses the earlier answer of ADR-0021. A partner whose SFTP
  server caps a file at 2 GiB cannot take a larger export. Rejected by R1.

## Consequences

Negative:

- A partner's load script that picks up one file per night has to collect all the parts of a split export and join them
  in number order (R2, R3).
- A split export is split for every partner, including a partner whose SFTP server has no cap (R1).

Follow-ups:

- The partner-relations team replaces example/partner-contracts ADR-0007 R3 to allow the parts and their checksum files.

## Open points

- **O1.** Where is a split export cut? The answers are: at the end of a CSV record, with the header only in the first
  part (assumed in R3); at the end of a CSV record, with the header repeated in every part; or at any byte. A repeated
  header or a cut at any byte changes R3. @integration-lead decides.
- **O2.** What is the exact largest file that the capped SFTP servers accept (P1, R1)? @integration-lead verifies it with
  the vendor documentation of each such server, or with a recorded test upload of 2147483648 bytes.
- **O3.** Does a split export also get a checksum file for the whole export, `<export name>.sha256`? The answers are: no,
  only the files that R4 requires (assumed); or yes, in addition to them. @integration-lead decides. It affects R4.
- **O4.** Are the checksum files of the parts uploaded to the partner? The answers are: yes (assumed in ADR-0022 R1); or
  no, they stay with the job. @integration-lead decides.
````

### File: docs/adr/0021-one-export-file-per-run.md

````markdown
# Write one export per partner and run

## Status

Proposed

### Owner

@integration-lead

### Participants and approvers

- Integration lead, @integration-lead: approves the rules.

### Related ADRs

- [example/partner-contracts ADR-0007: Deliver one file per partner and night](https://github.com/example/partner-contracts/blob/main/docs/adr/0007-one-file-per-night.md)
- [ADR-0023: Split an export larger than 2 GiB into parts](0023-split-an-export-larger-than-2-gib.md)

## Context

Partners load the export into their own systems with a script that picks up one file per night.

## Decision

We will write all orders of a partner and run into one export.

### Rules

#### Export files

- **R1** (`export`). The export file of a partner and run is named `<partner id>-<run date>.csv`, except that the parts
  of a split export are named as ADR-0023 R2 states, an exception that holds only while ADR-0023 R2 binds the change.
- **R2** (`export`). Each run writes exactly one export file per partner, whatever its size, except that a split export
  is written as ADR-0023 R1 states, an exception that holds only while ADR-0023 R1 binds the change.
- **R3** (`export`). A run for a partner with no orders writes an export file with the header line only.

### Justification

The partners' load scripts expect one file (R2), and an empty file tells them the run happened (R3).
````

### File: docs/adr/0022-upload-to-the-inbound-directory.md

````markdown
# Upload every export file to the partner's inbound directory

## Status

Proposed

### Owner

@integration-lead

### Participants and approvers

- Integration lead, @integration-lead: approves the rules.

### Related ADRs

- [ADR-0023: Split an export larger than 2 GiB into parts](0023-split-an-export-larger-than-2-gib.md)

## Context

Each partner's SFTP server has an `/inbound` directory that its load script reads.

## Decision

We will upload each export file to `/inbound` on the partner's SFTP server.

### Rules

#### Upload

- **R1** (`upload`). Every export file, every part of a split export (ADR-0023 R1), and every checksum file of a part
  (ADR-0023 R4) is uploaded to `/inbound` on the partner's SFTP server.
- **R2** (`upload`). A file is uploaded under a temporary name ending in `.tmp` and renamed once the upload completes.
````

### Message to the user

I added ADR-0023 as `Proposed`. I also edited two `Proposed` records on this branch:

- **ADR-0021:** ADR-0021 R1 and ADR-0021 R2 now have exceptions for split exports. I changed the title and Decision from "one export file" to "one export".
- **ADR-0022:** ADR-0022 R1 now covers the parts and their checksum files.

**Conflicts outside this branch**

- **example/partner-contracts ADR-0007 R3** says a partner receives exactly one order file per night. It is `Accepted`, so the partner-relations team needs a new record that replaces that rule. Until then, ADR-0023 R1 conflicts with it, and partners' load scripts may not handle parts. I recommend settling this with that team before ADR-0023 is accepted.
- **Pull request #152:** ADR-0024 R1 requires exactly one checksum file, `<export name>.sha256`, which conflicts with ADR-0023 R4. It needs an exception such as: "except for a split export, whose checksum files ADR-0023 R4 states, an exception that holds only while ADR-0023 R4 binds the change". If you answer yes to question 3, the exception has to keep the whole-export checksum file.
- **Pull request #140:** it edits ADR-0021 too, so expect to check the merge. Its ADR-0021 R4 (UTF-8) should also cover parts. Cutting at record ends (ADR-0023 R3) keeps characters whole, but cutting at any byte might not.

**Questions for you**

These are open points in ADR-0023 and block its acceptance:

1. Should parts be cut at the end of a CSV record, with the header only in `.part01`? I assumed so.
2. Do the capped servers accept exactly 2147483648 bytes? Some limits are one byte lower, at 2147483647.
3. Should a split export also get a checksum file for the whole export? I assumed not.
4. Should the parts' checksum files be uploaded to the partner? I assumed so.

Also check these:

- **Scope:** as written, every partner gets parts above 2 GiB, not only those with capped servers. If only capped partners should, ADR-0023 R1 needs that limit.
- **Completeness:** nothing tells a partner how many parts to expect. If their scripts could run during an upload, you may want a completion marker or a manifest.
- **Names:** I read `<export name>` as including `.csv`, for example `<partner id>-<run date>.csv.part01`.
- **Owner:** I copied @integration-lead as owner and approver from the existing records. Is that right for ADR-0023?
