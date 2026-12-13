## Request 1

### File: docs/adr/0023-split-exports-larger-than-2-gib-into-parts.md

````markdown
# Split an export larger than 2 GiB into parts of at most 2 GiB

## Status

Proposed

### Owner

@integration-lead

### Participants and approvers

- Integration lead, @integration-lead: approves the rules.

### Related ADRs

- [ADR-0021: Write one export file per partner and run, except for an export that ADR-0023 splits into parts](0021-one-export-file-per-run.md)
- [example/partner-contracts ADR-0007: Deliver one file per partner and night](https://github.com/example/partner-contracts/blob/main/docs/adr/0007-one-file-per-night.md)

## Context

Some partners' SFTP servers cap the size of a file at 2 GiB. An export larger than that cannot be uploaded to those
servers as one file, so those partners cannot receive it.

## Decision

We will write an export larger than 2 GiB as numbered parts of at most 2 GiB each. Each part gets its own checksum
file, and we upload the parts and their checksum files to the partner.

### Terms

- **export**: the CSV content of all orders of one partner and run, with its header line.
- **export name**: the file name that the naming rule of ADR-0021 R1 gives the export file of a partner and run.
- **part**: a file that a run writes in place of the export file, as R1 states.
- **part name**: the file name of a part, as R2 sets it.

### Rules

#### Parts

- **R1** (`export`). A run writes an export larger than 2 GiB (2147483648 bytes) as parts, and writes no file named
  `<export name>` for that partner and run. Each part holds at most 2147483648 bytes.
- **R2** (`export`). The parts of an export are named `<export name>.part01`, `<export name>.part02`, and so on. The
  number is two digits long, starts at `01`, and skips no number.
- **R3** (`export`). Concatenating the parts of an export in the order of their numbers gives the export, byte for
  byte.

#### Checksums

- **R4** (`export`). For each part, the run writes a checksum file named `<part name>.sha256` that holds the SHA-256 of
  that part.

#### Upload

- **R5** (`upload`). Each part, and the checksum file that R4 writes for it, is uploaded to `/inbound` on the partner's
  SFTP server.

### Implementation notes

Adds no requirement. Write the export as a stream, and start a new part each time the current part reaches 2147483648
bytes. The run only knows that an export needs parts once the export passes that size. At that point, rename the file
written so far to `<export name>.part01` and continue in `<export name>.part02`. Compute the SHA-256 of each part while
writing it, so that the run doesn't read a part a second time.

### Justification

A part of at most 2 GiB fits under the cap of every partner's SFTP server (R1). An export of up to 2 GiB still arrives
as one export file, so partners whose exports stay at or below that size see no change (R1). Part numbers with two
digits sort in order by name, so a load script that lists `/inbound` reads the parts in order (R2). A partner can rebuild
the export by concatenating the parts, for example with `cat`, and load it as before (R3). With a checksum for each
part, a partner can verify each part as it arrives and fetch only a damaged part again (R4). The parts and their
checksum files go to the directory that the partner's load script reads (R5).

### Alternatives considered

- **A1. Split only for partners whose SFTP server caps a file at 2 GiB, chosen by a setting for each partner.**
  Rejected by R1: R1 applies to every partner. The setting would have to match each partner's server, and a partner
  whose cap the setting misses would not receive an export larger than 2 GiB.
- **A2. Compress the export with gzip.** Compression doesn't put an upper bound on the file size, and every partner's
  load script would have to read a new format.
- **A3. Write one checksum file for the whole export.** A partner could verify the export only after receiving every
  part, and could not tell which part was damaged.

## Consequences

Positive:

- A partner whose SFTP server caps a file at 2 GiB receives exports larger than that.

Negative:

- A partner whose load script picks up one file per night can't load an export written as parts until the partner
  changes the script (R1, R2).
- For an export larger than 2 GiB, R1 contradicts the rule in example/partner-contracts ADR-0007 R3 on how many order
  files a partner receives per night. The contradiction lasts until that repository replaces the rule.
- R3 cuts parts at byte offsets, so a part can end in the middle of a line, and a part alone is not a valid CSV file
  (O2).

Follow-ups:

- Ask the partner-relations team to replace example/partner-contracts ADR-0007 R3 with a new record that lets a
  partner receive an export larger than 2 GiB as parts.
- Tell each partner that an export larger than 2 GiB arrives as parts, and how to verify the parts and rebuild the
  export (R2, R3, R4).

## Open points

- **O1.** Does the cap of the partners' SFTP servers allow 2147483648 bytes (2 GiB), or only 2147483647 bytes (the
  largest signed 32-bit value)? The answers under consideration are 2147483648 bytes, as R1 states, and 2147483647
  bytes. The integration lead decides after asking the partners concerned. This affects R1.
- **O2.** R3 assumes that parts are cut at byte offsets. The answers under consideration are: a cut at any byte, as R3
  states; a cut only at the end of a line; and a cut at the end of a line, with the header line repeated at the start
  of every part, so that each part is a valid CSV file. The integration lead decides with the partners. This affects R1
  and R3.
- **O3.** What does a checksum file contain? The answers under consideration are the lowercase hex digest alone, and
  one line in the `sha256sum` format, `<hex digest>  <part name>`, which `sha256sum -c` reads. The integration lead
  decides with the partners. This affects R4.
````

### File: docs/adr/0021-one-export-file-per-run.md

````markdown
# Write one export file per partner and run, except for an export that ADR-0023 splits into parts

## Status

Proposed

### Owner

@integration-lead

### Participants and approvers

- Integration lead, @integration-lead: approves the rules.

### Related ADRs

- [example/partner-contracts ADR-0007: Deliver one file per partner and night](https://github.com/example/partner-contracts/blob/main/docs/adr/0007-one-file-per-night.md)
- [ADR-0023: Split an export larger than 2 GiB into parts of at most 2 GiB](0023-split-exports-larger-than-2-gib-into-parts.md)

## Context

Partners load the export into their own systems with a script that picks up one file per night.

## Decision

We will write all orders of a partner and run into one export file, except for an export that ADR-0023 R1 has the run
write as parts.

### Rules

#### Export files

- **R1** (`export`). The export file of a partner and run is named `<partner id>-<run date>.csv`.
- **R2** (`export`). Each run writes exactly one export file per partner, whatever its size, except for an export that
  ADR-0023 R1 has the run write as parts. This exception holds only while ADR-0023 R1 binds the change.
- **R3** (`export`). A run for a partner with no orders writes an export file with the header line only.

### Justification

The partners' load scripts expect one file (R2), and an empty file tells them the run happened (R3).
````

### Message to the user

I added ADR-0023 as `docs/adr/0023-split-exports-larger-than-2-gib-into-parts.md`, with status `Proposed`. R1 to R3 cover the parts and how they're named, R4 the checksum file for each part, and R5 the upload of parts and checksum files to `/inbound`. I needed R5 because a part isn't an export file, so ADR-0022 R1 doesn't require uploading it.

**Changes to ADR-0021.** It's `Proposed` on this branch, so I gave way in ADR-0021 instead of superseding it:
- R2 now has an exception that points at ADR-0023 R1, and it holds only while ADR-0023 R1 binds.
- The title and the Decision sentence would have been false with that exception, so I corrected both.
- I added ADR-0023 under Related ADRs.

PR #140 edits the same file to add R4. Expect a text conflict around the title and R2 when the two branches merge, but no conflict in rule numbers.

**Rules outside this branch that now contradict ADR-0023:**
- **example/partner-contracts ADR-0007 R3** (`Accepted`, owned by the partner-relations team) contradicts ADR-0023 R1 for every export larger than 2 GiB. Because that record is accepted, the partner-relations team needs to replace R3 in a new record that lets a partner receive such an export as parts. Until then the two rules contradict each other. I added this as a follow-up in ADR-0023.
- **ADR-0024 R1 in PR #152** requires exactly one checksum file per partner, `<export name>.sha256`, holding the SHA-256 of the export file. That contradicts ADR-0023 R4 whenever an export is written as parts, and a split export has no export file to hash. ADR-0024 R1 needs an exception pointing at ADR-0023 R4, holding only while ADR-0023 R4 binds. The two rules contradict each other until PR #152 adds it.

**Questions:**
1. Should a split export also get one checksum file for the whole export, `<export name>.sha256`? ADR-0023 neither requires nor forbids one. Your answer decides how the exception in ADR-0024 R1 should read.
2. Is @integration-lead the right owner and approver for ADR-0023? I copied them from ADR-0021 and ADR-0022.
3. Can an export grow past 198 GiB (99 parts)? R2 uses two-digit part numbers as you described, and I didn't add a rule for a 100th part because that size seems unlikely. If it can happen, R2 needs a decision on the width of the number.

Open points O1 to O3 keep ADR-0023 at `Proposed` until they're answered:
- **O1:** whether the 2 GiB cap means 2147483648 or 2147483647 bytes.
- **O2:** whether parts are cut at any byte, only at the end of a line, or at the end of a line with the header line repeated in each part.
- **O3:** the format of the checksum file.
