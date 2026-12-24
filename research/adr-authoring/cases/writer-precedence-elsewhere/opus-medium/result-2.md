## Request 1

### File: docs/adr/0023-split-exports-larger-than-2-gib.md

````markdown
# Split an export larger than 2 GiB into parts, each with its own checksum file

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

The SFTP servers of some partners cap a file at 2 GiB, so these partners cannot take a larger export as one file.

### Premises

- **P1** (R1). An SFTP server that caps a file at 2 GiB accepts a file of exactly 2147483648 bytes. If a server's cap is
  lower, such as 2147483647 bytes, a part that meets R1 can still be too large for that server, and its upload fails.

## Decision

We will split an export larger than 2 GiB into parts of at most 2 GiB each and write a checksum file for each part.

### Terms

- **2 GiB**: 2147483648 bytes.
- **export**: the header line and all order lines that one run produces for one partner. Its size is the number of bytes
  it takes when written to one file.
- **export name**: the whole file name that ADR-0021 R1 sets for a partner and run, extension included.
- **part**: an export file that holds one consecutive piece of an export that R1 splits.

### Rules

#### Parts

- **R1** (`export`). For every partner, a run writes an export larger than 2 GiB as two or more parts of at most 2 GiB
  each, and writes no file that holds the whole export.
- **R2** (`export`). A part is named `<export name>.part<number>`, where `<number>` counts the parts of the export from 1
  in the order of their content and is zero-padded to two digits: `<export name>.part01`, `<export name>.part02`, and so
  on.
- **R3** (`export`). The parts of an export, concatenated in the order of their numbers, are byte for byte the export.

#### Checksum files

- **R4** (`export`). For each part, a run writes one checksum file, `<part name>.sha256`, holding the SHA-256 of that
  part.

### Alternatives considered

- **A1. Write one export file per partner and run, whatever its size.** This was the earlier answer of ADR-0021 R2.
  Rejected by R1: a partner whose SFTP server caps a file at 2 GiB cannot take a larger export.

## Consequences

Negative:

- A partner whose export exceeds 2 GiB needs a load script that accepts parts, even where its SFTP server has no cap
  (R1). In return, partners with a cap can take the export.
- The part names do not show how many parts an export has (R2), so a load script cannot tell from them whether the last
  part is missing.

Follow-ups:

- In `example/partner-contracts`, write a record that replaces
  example/partner-contracts ADR-0007 R3 with a rule that exempts an export split under
  example/order-export ADR-0023 R1.
- Have each partner whose export can exceed 2 GiB adapt its load script to parts.

## Open points

- **O1.** Where may an export be cut? R3 assumes that the header line appears only once, at the start of the first part.
  The answers under consideration are a cut at any byte, a cut only between lines, and a cut only between lines with the
  header line repeated in every part. The last answer would change R3. The owner of this record decides. Affects R3.
- **O2.** Does P1 hold for every partner server that caps a file at 2 GiB? The owner of this record verifies it. The
  server's documentation, or a recorded upload of a file of 2147483648 bytes to each such server, resolves it.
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
- [ADR-0023: Split an export larger than 2 GiB into parts, each with its own checksum file](0023-split-exports-larger-than-2-gib.md)

## Context

Partners load the export into their own systems with a script that picks up one file per night.

## Decision

We will write all orders of a partner and run into one export file, except for an export that is split.

### Rules

#### Export files

- **R1** (`export`). The export file of a partner and run is named `<partner id>-<run date>.csv`, except for an export
  that ADR-0023 R1 splits, whose file names ADR-0023 R2 sets. This exception holds only while ADR-0023 R1 and
  ADR-0023 R2 bind the change.
- **R2** (`export`). Each run writes exactly one export file per partner, whatever its size, except for an export that
  ADR-0023 R1 splits. This exception holds only while ADR-0023 R1 binds the change.
- **R3** (`export`). A run for a partner with no orders writes an export file with the header line only.

### Justification

The partners' load scripts expect one file (R2), and an empty file tells them the run happened (R3).
````

### Message to the user

I added ADR-0023 as `Proposed`: an export larger than 2 GiB is split into parts, and each part gets its own checksum file. It conflicts with one rule in PR #152 and one in `example/partner-contracts`, and neither can be fixed from this branch.

**Changes to ADR-0021**

ADR-0021 is still `Proposed`, so I edited it in place:

- ADR-0021 R2 (one file per run) and ADR-0021 R1 (the file name) now make an exception for a split export.
- I corrected its title and Decision sentence to match.

ADR-0022 needs no edit. ADR-0023 defines a part as an export file, so ADR-0022 R1 covers uploading the parts.

**Conflicts to resolve elsewhere**

- **PR #152:** ADR-0024 R1 requires exactly one checksum file per partner and run, which contradicts ADR-0023 R4 for a split export. ADR-0024 R1 needs this addition: "except for an export that ADR-0023 R1 splits, whose checksum files ADR-0023 R4 decides. This exception holds only while ADR-0023 R1 and ADR-0023 R4 bind the change." Its title and Decision sentence may need the same correction.
- **`example/partner-contracts`:** example/partner-contracts ADR-0007 R3 allows a partner exactly one order file per night. That record is `Accepted`, so the partner-relations team would need a new record that replaces the rule with one exempting split exports. I listed this as a follow-up in ADR-0023. Until then the two rules conflict, so I suggest agreeing this with that team before you accept ADR-0023.

**PR #140** also edits ADR-0021, so you may get a merge conflict there. I added no rule to ADR-0021, so the number of its new ADR-0021 R4 stays free. If parts may be cut at any byte, a cut could fall inside a UTF-8 character, and ADR-0021 R4 would then need to say how it applies to parts.

**Questions**

1. Who owns ADR-0023, and who approves it? I left placeholders. Is it @integration-lead, as for the other two records?
2. Where may an export be cut: at any byte, only between lines, or only between lines with the header repeated in every part? I assumed that joining the parts gives back the original export, so the header appears only once (ADR-0023 R3, ADR-0023 O1).
3. Do the capped servers accept a file of exactly 2 GiB (2147483648 bytes)? Some 2 GiB limits are really 2147483647 bytes, and a full-size part would then fail to upload. If so, the maximum part size must be lower (ADR-0023 P1, ADR-0023 O2).
4. Should the checksum files be uploaded to `/inbound` too? ADR-0022 R1 covers only export files. If yes, I suggest adding a rule to ADR-0022.
5. How should a partner know that all parts have arrived? The names don't show the total, so a missing last part could go unnoticed. ADR-0023 lists this as a cost. A manifest or a count in the name would solve it, but would be an additional decision.

ADR-0023 can't be accepted until questions 2 and 3 are settled.
