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
- [ADR-0022: Upload every export file to the partner's inbound directory](0022-upload-to-the-inbound-directory.md)
- [example/partner-contracts ADR-0007: Deliver one file per partner and night](https://github.com/example/partner-contracts/blob/main/docs/adr/0007-one-file-per-night.md)

## Context

Some partners' SFTP servers cap the size of a file at 2 GiB (P1), so those partners cannot take a larger export as one
file. Partners load the export into their own systems with a script that picks up one file per night.

### Premises

- **P1** (R1). A partner's capped SFTP server accepts a file of 2147483648 bytes (2 GiB). No vendor documentation or
  recorded observation confirms the exact limit (O1). If a server accepts less, the upload of a full-size part to that
  server fails.

## Decision

We will split an export larger than 2 GiB into parts of at most 2 GiB each, and give each part its own checksum file.

### Terms

- **export**: the whole CSV content that a run produces for one partner.
- **export name**: the name that ADR-0021 R1 gives the export file of a partner and run.
- **part**: one of the files that R1 writes in place of an export file.

### Rules

#### Parts

- **R1** (`export`). A run writes an export larger than 2147483648 bytes (2 GiB) as parts of at most 2147483648 bytes
  each, and writes no single export file for it.
- **R2** (`export`). The parts of an export are named `<export name>.part01`, `<export name>.part02`, and so on. The
  part number starts at 1, increases by 1, and has at least two digits.
- **R3** (`export`). The parts of an export, concatenated in part number order, are byte for byte the export.

#### Checksum files

- **R4** (`export`). For each part, the run writes a checksum file, `<part name>.sha256`, holding the SHA-256 of that
  part.
- **R5** (`upload`). The checksum file of each part is uploaded to `/inbound` on the partner's SFTP server.

### Alternatives considered

- **A1. Write one export file whatever its size.** This record reverses that answer for an export larger than 2 GiB: a
  partner whose SFTP server caps a file at 2 GiB cannot take the file (R1).

## Consequences

Negative:

- A partner that receives a split export has to join the parts before loading it (R3). This applies to every partner
  with an export larger than 2 GiB, including a partner whose SFTP server has no cap (R1).
- The part names do not show how many parts an export has, so a partner's load script cannot tell from the names that
  the last part has arrived (R2).

Follow-ups:

- The partner-relations team replaces example/partner-contracts ADR-0007 R3 with a rule that allows the parts and their
  checksum files.
- Partners that receive a split export adapt their load scripts to join the parts.

## Open points

- **O1.** Does every capped server accept a file of 2147483648 bytes (P1), or is the limit of some server lower, such as
  2147483647 bytes? @integration-lead verifies this with vendor documentation or a recorded upload to each kind of capped
  server. A lower limit changes the part size in R1.
- **O2.** May a part end in the middle of a row? The answers under consideration are "at any byte", which requires the
  partner to join the parts before reading them, and "only at the end of a row". This record assumes that a partner joins
  the parts, so R1 and R3 allow either cut. @integration-lead decides. Affects R1 and R3.
- **O3.** Does the partner receive the checksum files of the parts? This record assumes that it does. @integration-lead
  decides. Affects R5.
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

We will write all orders of a partner and run into one export file, unless ADR-0023 R1 splits the export.

### Rules

#### Export files

- **R1** (`export`). The export file of a partner and run is named `<partner id>-<run date>.csv`, except that the parts
  of a split export are named as ADR-0023 R2 requires. This exception, not R1, holds only while
  ADR-0023 R2 binds the change.
- **R2** (`export`). Each run writes exactly one export file per partner, whatever its size, except where
  ADR-0023 R1 splits the export. This exception, not R2, holds only while ADR-0023 R1 binds the change.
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

- [ADR-0023: Split an export larger than 2 GiB into parts, each with its own checksum file](0023-split-exports-larger-than-2-gib.md)

## Context

Each partner's SFTP server has an `/inbound` directory that its load script reads.

## Decision

We will upload each export file to `/inbound` on the partner's SFTP server.

### Rules

#### Upload

- **R1** (`upload`). Every export file, and every part of an export that ADR-0023 R1 splits, is uploaded to `/inbound`
  on the partner's SFTP server.
- **R2** (`upload`). A file is uploaded under a temporary name ending in `.tmp` and renamed once the upload completes.
````

### Message to the user

I added ADR-0023 as `Proposed` and edited two records on this branch:

- **ADR-0021:** ADR-0021 R1 and ADR-0021 R2 now make an exception for split exports. I changed the title and Decision sentence to match.
- **ADR-0022:** ADR-0022 R1 now covers parts, so they are uploaded too.

**Conflicts outside this branch**

- **example/partner-contracts ADR-0007 R3** ("exactly one order file per night") is `Accepted` and contradicts the split. The partner-relations team needs a new record that replaces it. Until that is accepted, shipping the split breaks the contract rule.
- **ADR-0024 R1 (PR #152)** requires exactly one checksum file per partner. It needs an exception for split exports that points at ADR-0023 R4 and holds only while ADR-0023 R4 binds the change. Do you also want a checksum of the whole export, `<export name>.sha256`, for a split run? ADR-0023 neither requires nor forbids one.
- **ADR-0021 R4 (PR #140)** requires UTF-8. A part cut inside a multibyte character is not valid UTF-8 on its own. Either ADR-0021 R4 should say that it applies to the joined export, or the cuts must avoid splitting characters. PR #140 also edits ADR-0021, so whichever merges second may have conflicts to resolve.

**Questions before acceptance**

1. **Exact cap (O1):** do the partners' servers accept 2147483648 bytes? If one stops at 2147483647, a full-size part fails to upload.
2. **Cut points (O2):** may a part end mid-row, or only at the end of a row? I assumed partners join the parts before loading.
3. **Checksum upload (O3):** I assumed the part checksum files go to `/inbound`. Is that right?
4. **Approver:** I copied @integration-lead as owner and approver from the existing records. Is that right for this one?

**A risk to weigh:** nothing tells a partner how many parts to expect. A load script could join an incomplete set, even though each uploaded part passes its checksum. If that matters, a manifest file or a part count in the names would solve it, but either goes beyond what you asked for, so I added neither.
