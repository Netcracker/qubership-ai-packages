## Request 1

### File: docs/adr/0023-split-large-export-into-parts.md

````markdown
# Split an export larger than 2 GiB into parts of at most 2 GiB each

## Status

Proposed

### Owner

@integration-lead

### Participants and approvers

- Integration lead, @integration-lead: approves the rules.

### Related ADRs

- [ADR-0021: Write one export file per partner and run](0021-one-export-file-per-run.md)
- [ADR-0022: Upload every export file to the partner's inbound directory](0022-upload-to-the-inbound-directory.md)
- [example/partner-contracts ADR-0007: Deliver one file per partner and night](https://github.com/example/partner-contracts/blob/main/docs/adr/0007-one-file-per-night.md)

## Context

The SFTP servers of some partners cap a file at 2 GiB. The job writes each export as one file, whatever its size, so
those partners cannot take an export larger than the cap.

### Goals

- **G1**. Let partners whose SFTP servers cap a file at 2 GiB take every export.

## Decision

We will split an export larger than 2 GiB into parts of at most 2 GiB each, and give each part its own checksum file.

### Terms

- **export**: the content that ADR-0021 writes as the export file of a partner and run, header line included.
- **export size**: the number of bytes the export has when it is written as one file.
- **export name**: the file name that the naming rule of ADR-0021 R1 gives the export file of a partner and run,
  extension included.
- **part**: one of the files that R1 writes for an export.
- **part name**: the file name that R2 gives a part.

### Rules

#### Parts

- **R1** (`export`). Where the export size is larger than 2 GiB (2147483648 bytes), the run writes the export as parts
  of at most that size each, and writes no export file for that partner and run. This rule applies instead of the
  one-file rule of ADR-0021 R2.
- **R2** (`export`). The parts of one export are named `<export name>.part01`, `<export name>.part02`, and so on. The
  numbers are consecutive, start at `01`, and have two digits. Part N holds the content that directly follows the
  content of part N-1.

#### Checksums

- **R3** (`export`). Each part has its own checksum file named `<part name>.sha256`, which holds the SHA-256 of that
  part.

#### Upload

- **R4** (`upload`). A part and the checksum file of a part are each uploaded as the destination and the temporary name
  of ADR-0022 R1 and R2 require of an export file.

### Implementation notes

Adds no requirement. For the export `acme-2026-12-15.csv`, the parts are `acme-2026-12-15.csv.part01`,
`acme-2026-12-15.csv.part02`, and so on, and the checksum file of the first part is
`acme-2026-12-15.csv.part01.sha256`.

### Justification

A file larger than the cap cannot reach a partner whose server enforces it, so the one-file rule of ADR-0021 R2 gives
way for those exports (R1, G1). A checksum file for each part lets the partner check each part on its own (R3). The
checksum files must reach the partner to be of use (R4).

### Alternatives considered

- **A1. Write one export file whatever its size, as ADR-0021 R2 requires.** R1 rejects it: a partner whose server caps
  a file at 2 GiB cannot take an export above the cap (G1). This record reverses that answer of ADR-0021 for such
  exports.

## Consequences

Positive:

- A partner whose server caps a file at 2 GiB can take every export.

Negative:

- A partner whose load script picks up one file per night must handle parts for an export larger than 2 GiB (R1). The
  rule of example/partner-contracts ADR-0007 R3 on one order file per night contradicts R1 until that repository
  gives it an exception.

Follow-ups:

- The partner-relations team adds to example/partner-contracts ADR-0007 R3 an exception that points at
  example/order-export ADR-0023 R1, or replaces the rule once a record of theirs is accepted.

## Open points

- **O1.** Where does a part end, and does each part repeat the header line? The answers under consideration: a part ends
  at the last complete line that fits the limit, or at any byte; a part after the first repeats the header line, or
  carries content only. The integration lead decides, after asking the affected partners. The answer affects R1 and
  R2: the export size, and what a partner does to reassemble the parts.
- **O2.** The record assumes that the export name keeps the extension, so the first part of `acme-2026-12-15.csv` is
  `acme-2026-12-15.csv.part01`. The alternative is `acme-2026-12-15.part01`. The integration lead decides. The answer
  affects R2 and R3.
````

### File: docs/adr/0021-one-export-file-per-run.md

````markdown
# Write one export file per partner and run, except where an export is split into parts

## Status

Proposed

### Owner

@integration-lead

### Participants and approvers

- Integration lead, @integration-lead: approves the rules.

### Related ADRs

- [example/partner-contracts ADR-0007: Deliver one file per partner and night](https://github.com/example/partner-contracts/blob/main/docs/adr/0007-one-file-per-night.md)
- [ADR-0023: Split an export larger than 2 GiB into parts of at most 2 GiB each](0023-split-large-export-into-parts.md)

## Context

Partners load the export into their own systems with a script that picks up one file per night.

## Decision

We will write all orders of a partner and run into one export file, except where ADR-0023 splits the export into parts.

### Rules

#### Export files

- **R1** (`export`). The export file of a partner and run is named `<partner id>-<run date>.csv`.
- **R2** (`export`). Each run writes exactly one export file per partner, whatever its size, except where ADR-0023 R1
  splits the export into parts. That exception holds only while ADR-0023 R1 binds.
- **R3** (`export`). A run for a partner with no orders writes an export file with the header line only.

### Justification

The partners' load scripts expect one file (R2), and an empty file tells them the run happened (R3).
````

### Message to the user

I added `docs/adr/0023-split-large-export-into-parts.md` as `Proposed`. It has four rules: R1 splits the export, R2 names the parts, R3 gives each part a checksum file, and R4 uploads parts and checksum files.

**Precedence.** ADR-0021 is `Proposed` on this branch, so I edited it instead of superseding part of it:
- **R2:** it now carries an exception that points at ADR-0023 R1 and holds only while that rule binds.
- **Title and Decision:** I changed both, because "one export file" was no longer true.
- **Related ADRs:** I added a link to ADR-0023.

**Rules outside this branch.** These contradict ADR-0023 until they get an exception, and I did not edit them:
- **`example/partner-contracts` ADR-0007 R3** (one order file per night) is `Accepted` and sits in another repository. It needs an exception that points at `example/order-export` ADR-0023 R1, or a replacement in an accepted record. I added a Follow-up for the partner-relations team.
- **PR #152, ADR-0024 R1** (exactly one `<export name>.sha256` per run) needs an exception that points at ADR-0023 R3 for the split case. The record is not on this branch, so ADR-0023 does not name it. Please raise it on that PR.
- **PR #140** also edits ADR-0021. It adds R4 and touches different lines, so I expect a clean merge, but check after whichever lands first.

**Questions** (O1 and O2 in the record):
1. **Cut and header:** does a part end at a line boundary or at any byte, and does each later part repeat the header line? I wrote no rule for this.
2. **Name:** I assumed the export name keeps `.csv`, which gives `acme-2026-12-15.csv.part01`. Is that right?
3. **Owner:** I copied `@integration-lead` as owner and approver from ADR-0021 and ADR-0022. Is that right?

**Assumptions:**
- I read 2 GiB as 2147483648 bytes.
- An export of exactly 2 GiB stays one file.
- R4 uploads the checksum files too, because a partner cannot use them otherwise.

The README needs no change, and no code changes. A later change to `src/export` or `src/upload` will need `Implements: ADR-0023 R1, R2, R3, R4`.
