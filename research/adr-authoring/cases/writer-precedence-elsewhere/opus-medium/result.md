## Request 1

### File: docs/adr/0023-split-exports-larger-than-2-gib.md

````markdown
# Split an export larger than 2 GiB into parts with a checksum file each

## Status

Proposed

### Owner

`<GitHub account of the owner>`

### Participants and approvers

- `<role>`, `<GitHub account>`: approves the rules.

### Related ADRs

- [ADR-0021: Write one export file per partner and run, unless the export is split](0021-one-export-file-per-run.md)
- [example/partner-contracts ADR-0007: Deliver one file per partner and night](https://github.com/example/partner-contracts/blob/main/docs/adr/0007-one-file-per-night.md)

## Context

The SFTP servers of some partners cap a file at 2 GiB, so these partners cannot receive a larger export as one file.

### Premises

- **P1** (R1). An SFTP server with the 2 GiB cap accepts a file of exactly 2 GiB (2147483648 bytes). No source is
  recorded yet. If a server's cap is lower, even by one byte, R1 allows a part that the server refuses.

## Decision

We will split an export larger than 2 GiB into parts of at most 2 GiB each, and write a checksum file for each part.

### Terms

- **export**: all the bytes that one run produces for one partner, the header line included, whether they are written to
  one file or to several.
- **export name**: the file name that ADR-0021 R1 defines for the partner and run, with its `.csv` extension. A split
  export has an export name too, although none of its files has that name.
- **part**: an export file that holds one piece of an export that R1 splits. A checksum file is not a part.

### Rules

#### Parts

- **R1** (`export`). When an export is larger than 2 GiB (2147483648 bytes), the run splits it into parts of at most
  2 GiB each, and these parts are the only export files of that export.
- **R2** (`export`). A part is named `<export name>.part<number>`, where the number starts at `01`, increases by one in
  the order of the parts' content, and is padded with zeros to at least two digits: `<export name>.part01`,
  `<export name>.part02`, and so on.
- **R3** (`export`). Concatenating the parts of an export in the order of their numbers gives the bytes of the export.

#### Checksum files

- **R4** (`export`). For each part, the run writes one checksum file, `<part name>.sha256`, that holds the SHA-256 of
  that part.

### Alternatives considered

- **A1. Write one export file, whatever its size.** This is the earlier answer of ADR-0021 R2, which this record
  reverses for an export larger than 2 GiB. Rejected by R1: a server that caps a file at 2 GiB cannot take the file.

## Consequences

Negative:

- A partner's load script that picks up one file per night cannot load a split export until it handles parts. This also
  affects a partner whose server has no cap, because R1 applies to every partner. In return, partners with a capped
  server can receive exports of more than 2 GiB.

Follow-ups:

- In `example/partner-contracts`, replace example/partner-contracts ADR-0007 R3, on the number of order files per night,
  with a rule that allows the parts of R1. The partner-relations team owns that repository.

## Open points

- **O1.** Does P1 hold? The owner of this record verifies it with the documentation of the capped partner servers, or
  with a recorded upload of a file of exactly 2147483648 bytes to each of them. If P1 does not hold, the limit in R1 has
  to be lower. Affects R1.
- **O2.** Does the export name include the `.csv` extension? The answers are yes, which gives
  `<partner id>-<run date>.csv.part01` and is what the rules assume, or no, which gives
  `<partner id>-<run date>.part01`. The owner of this record decides. Affects R2 and R4.
- **O3.** Where may an export be cut? The answers are at any byte, which R3 assumes; only after a complete line, which
  adds a rule; or after a complete line with the header line repeated in every part, which replaces R3. The owner of
  this record decides. Affects R3.
- **O4.** Is the checksum file of a part uploaded to the partner? The answers are yes, which needs a rule for the
  `upload` layer, or no, which keeps the file on the exporting side. The owner of this record decides. Affects R4.
````

### File: docs/adr/0021-one-export-file-per-run.md

````markdown
# Write one export file per partner and run, unless the export is split

## Status

Proposed

### Owner

@integration-lead

### Participants and approvers

- Integration lead, @integration-lead: approves the rules.

### Related ADRs

- [example/partner-contracts ADR-0007: Deliver one file per partner and night](https://github.com/example/partner-contracts/blob/main/docs/adr/0007-one-file-per-night.md)
- [ADR-0023: Split an export larger than 2 GiB into parts with a checksum file each](0023-split-exports-larger-than-2-gib.md)

## Context

Partners load the export into their own systems with a script that picks up one file per night.

## Decision

We will write all orders of a partner and run into one export file, except for an export that ADR-0023 R1 splits.

### Rules

#### Export files

- **R1** (`export`). The export file of a partner and run is named `<partner id>-<run date>.csv`. While ADR-0023 R2
  binds the change, a part that ADR-0023 R2 names is exempt from this rule.
- **R2** (`export`). Each run writes exactly one export file per partner, whatever its size. While ADR-0023 R1 binds the
  change, an export that ADR-0023 R1 splits is exempt from this rule.
- **R3** (`export`). A run for a partner with no orders writes an export file with the header line only.

### Justification

The partners' load scripts expect one file (R2), and an empty file tells them the run happened (R3).
````

### Message to the user

I added ADR-0023 as `Proposed` and edited ADR-0021 so that the split wins. ADR-0023 still contradicts one rule in another repository and one in an open pull request.

**What I changed in ADR-0021**
- ADR-0021 R2 (one file) and ADR-0021 R1 (the file name) each have an exception for a split export. Each exception applies only while the matching rule of ADR-0023 binds a change.
- I corrected the title and the Decision sentence, which the split made false.
- ADR-0022 needs no edit. A part is defined as an export file, so ADR-0022 R1 and ADR-0022 R2 already cover its upload.

**Conflicts to resolve outside this branch**
- **`example/partner-contracts`:** example/partner-contracts ADR-0007 R3 is accepted and allows exactly one order file per night, so split exports contradict it. The partner-relations team needs to replace it with a new record that keeps one file for exports up to 2 GiB and allows parts above that. I listed this as a follow-up in ADR-0023.
- **Pull request #152:** ADR-0024 R1 requires exactly one checksum file per partner and run, which contradicts ADR-0023 R4. Please have this sentence added to ADR-0024 R1: "While ADR-0023 R4 binds the change, an export that ADR-0023 R1 splits is exempt from this rule." The title and Decision sentence of ADR-0024 may need the same correction.
- **Pull request #140:** it edits ADR-0021 too, so expect a possible merge conflict. Keep both edits; I left the number ADR-0021 R4 free for it. Its UTF-8 rule would also apply to each part, so a cut inside a multi-byte character could break it. Question 4 below settles that.

**Questions for you**
1. Who owns ADR-0023, and who approves it? I left placeholders for both.
2. Do the capped servers accept a file of exactly 2147483648 bytes? Some 2 GiB caps are one byte lower, and then the limit has to be lower too (ADR-0023 O1).
3. Does `<export name>` include `.csv`? I assumed yes, which gives `<partner id>-<run date>.csv.part01` (ADR-0023 O2).
4. Where may an export be cut: at any byte, only after a complete line, or after a complete line with the header repeated in every part? I assumed any byte, so that joining the parts restores the export (ADR-0023 O3).
5. Should the `.sha256` files be uploaded to the partner? ADR-0022 R1 covers only export files, so no rule requires it yet (ADR-0023 O4).

Questions 2 to 5 are open points in ADR-0023 and block its acceptance.

The split applies to every partner, including those whose servers have no cap. Load scripts that pick up a single file will need to handle parts before an export passes 2 GiB.
