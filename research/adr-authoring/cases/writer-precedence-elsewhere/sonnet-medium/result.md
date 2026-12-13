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

- [ADR-0021: Write one export file per partner and run](0021-one-export-file-per-run.md)
- [example/partner-contracts ADR-0007: Deliver one file per partner and night](https://github.com/example/partner-contracts/blob/main/docs/adr/0007-one-file-per-night.md)

## Context

The SFTP servers of some partners cap a file at 2 GiB (2147483648 bytes). The export of one partner and run can be
larger than that, and such a server cannot take it as one file.

## Decision

We will split an export larger than 2 GiB into parts of at most 2 GiB each, and write a checksum file for each part.

### Terms

- **part limit**: 2 GiB, which is 2147483648 bytes.
- **export size**: the size in bytes, header line included, of the export file that the run would write for the partner
  and run if it did not split the export.
- **export name**: the file name that the export file naming of ADR-0021 R1 gives to the export of the partner and run,
  whether or not the run splits it.
- **part**: a file that R1 writes. A part is not an export file.
- **part name**: the file name of a part, as R2 gives it.

### Rules

#### Parts

- **R1** (`export`). Where the export size of a partner and run is larger than the part limit, the run writes the
  export as parts of at most the part limit each, and writes no export file for that partner and run.
- **R2** (`export`). A part is named `<export name>.part<NN>`, where `<NN>` is the position of the part in the export,
  starting at 01 and zero-padded to at least two digits.

#### Checksums

- **R3** (`export`). For each part, the run writes a checksum file named `<part name>.sha256` that holds the SHA-256 of
  that part.

### Justification

A server that caps a file at 2 GiB cannot take a larger single file, so the export is written as files of at most the
part limit (R1). The one export file per run of ADR-0021 R2 would block this, so that rule gets an exception that
points at R1. The numbered names tell a partner which parts belong together and in which order (R2). A checksum file
for each part lets the partner verify each file it receives, which is the unit that crosses the SFTP server (R3).

## Consequences

Negative:

- A partner that receives a split export gets several files for one night, and its load script has to join them in
  the order of their names (R1, R2). Rule R3 of ADR-0007 in `example/partner-contracts` requires exactly one order
  file per night, so it contradicts R1 until that repository records an exception.

Follow-ups:

- The partner-relations team records, in `example/partner-contracts`, a new record that replaces rule R3 of ADR-0007
  for an export that R1 splits, because ADR-0007 is `Accepted`. This record and that one are accepted together.

## Open points

- **O1.** Are the parts and their checksum files uploaded to `/inbound`, and under the temporary `.tmp` name of
  ADR-0022 R2? The answers under consideration are to widen the upload rules of ADR-0022 R1 and R2 to cover parts and
  checksum files, or to add an `upload` rule to this record. The integration lead decides. It affects R1 to R3, and
  without an answer the upload of a part is the implementer's choice.
- **O2.** Does each part end on a row boundary, and does each part begin with the header line? The answers under
  consideration are to cut at any byte, so that joining the parts in order gives the export, or to cut at a row
  boundary and repeat the header line in each part. The integration lead decides, with the partner-relations team. It
  affects R1 and R2.
````

### File: docs/adr/0021-one-export-file-per-run.md

````markdown
# Write one export file per partner and run, except an export that ADR-0023 splits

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

We will write all orders of a partner and run into one export file, except an export that ADR-0023 R1 splits into
parts.

### Rules

#### Export files

- **R1** (`export`). The export file of a partner and run is named `<partner id>-<run date>.csv`.
- **R2** (`export`). Each run writes exactly one export file per partner, whatever its size, except for an export that
  ADR-0023 R1 splits into parts. This exception holds only while ADR-0023 R1 binds the change.
- **R3** (`export`). A run for a partner with no orders writes an export file with the header line only.

### Justification

The partners' load scripts expect one file (R2), and an empty file tells them the run happened (R3).
````

### Message to the user

I added ADR-0023 as `Proposed`. It has three `export` rules: the split (R1), the part names (R2), and one checksum file per part (R3).

**Edits to ADR-0021.** It is `Proposed` on this branch, so I gave its R2 an exception that points at ADR-0023 R1. I also changed its title and Decision sentence, which the exception would otherwise make false, and added ADR-0023 under its Related ADRs. PR #140 edits the same file, so expect a merge conflict with its R4. Its UTF-8 rule is also relevant to O2 below, because cutting at an arbitrary byte can split a character.

**Rules in other places that contradict this change:**
- **PR #152, ADR-0024 R1** requires exactly one checksum file per partner, named `<export name>.sha256`. That contradicts my R3. Until PR #152 adds an exception for an export that ADR-0023 R1 splits, the two contradict. I did not cite ADR-0024 in the record, because it is not on this branch.
- **`example/partner-contracts` ADR-0007 R3** requires exactly one order file per night. It is `Accepted` and owned by the partner-relations team, so it needs a new record there that replaces R3 for a split export. I added that as a follow-up. The two records should be accepted together.

**Questions that block acceptance:**
- **O1:** Are the parts and their checksum files uploaded to `/inbound`, and with the `.tmp` rename? ADR-0022 R1 covers "every export file", and I defined a part as not an export file. Should I widen ADR-0022 or add an `upload` rule to ADR-0023?
- **O2:** Does each part end on a row boundary, and does each part repeat the header line? Or is the file cut at any byte?

**Assumptions to confirm:**
- I put `@integration-lead` as owner and approver, copying the other records. Please confirm the owner, and say whether the partner-relations team must approve.
- "Larger than 2 GiB" means 2147483648 bytes of CSV, header included, before the split. An export of exactly 2 GiB stays one file.
- I wrote no rule for more than 99 parts. The names would pass `.part99` only at about 198 GiB, and the rule would cost more than the case is worth.

Code under `src/export` that implements these rules ends its commit message and pull request description with `Implements: ADR-0023 R1, R2, R3`. The README leaves `Proposed` records non-binding, so this record binds nothing until it is accepted.
