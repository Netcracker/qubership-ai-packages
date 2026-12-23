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

- [ADR-0021: Write one export file per partner and run, unless its size requires parts](0021-one-export-file-per-run.md)
- [example/partner-contracts ADR-0007: Deliver one file per partner and night](https://github.com/example/partner-contracts/blob/main/docs/adr/0007-one-file-per-night.md)

## Context

Some partners' SFTP servers cap a file at 2 GiB, so they cannot take a larger export as one file. Partners load the
export into their own systems with a script that picks up one file per night.

## Decision

We will split an export larger than 2 GiB into parts of at most 2 GiB each and write a checksum file for each part.

### Terms

- **export**: all orders of one partner and run in CSV form, before any split.
- **export name**: the file name that [ADR-0021 R1](0021-one-export-file-per-run.md) gives the export file of a partner
  and run, including `.csv`.
- **part**: one of the files that an export is split into.

### Rules

#### Parts

- **R1** (`export`). A run writes an export larger than 2 GiB (2147483648 bytes) as parts of at most 2 GiB each, in
  place of one export file.
- **R2** (`export`). The parts of an export are named `<export name>.part01`, `<export name>.part02`, and so on, in the
  order of their content.

#### Checksum files

- **R3** (`export`). For each part, a run writes a checksum file named `<part name>.sha256` that holds the SHA-256 of
  that part.

### Justification

Parts of at most 2 GiB fit on a server with that cap (R1). Numbered names give the partner the order of the parts (R2).
A checksum file for each part lets the partner verify each file it receives (R3).

### Alternatives considered

- **A1. Write one export file whatever its size.** A partner whose server caps a file at 2 GiB cannot take a larger
  export. Rejected by R1.

## Consequences

Negative:

- A partner whose load script picks up one file per night has to change it to collect and join the parts of a large
  export.
- The part names do not show how many parts there are, so a partner cannot tell from the names whether the last part
  has arrived.
- R1 applies to every partner, so a partner whose server has no cap also receives parts.

Follow-ups:

- Ask the partner-relations team to replace
  [example/partner-contracts ADR-0007 R3](https://github.com/example/partner-contracts/blob/main/docs/adr/0007-one-file-per-night.md),
  which covers how many order files a partner receives per night, so that it allows the parts of a split export.
- Tell partners how a large export arrives, so that they can adapt their load scripts.

## Open points

- **O1.** Where does a part end? The answers under consideration are: at any byte, so that joining the parts restores
  the export; at a line boundary, with the header line only in the first part; or at a line boundary, with the header
  line in every part. @integration-lead decides. Affects R1.
- **O2.** Does `<export name>` include `.csv`? This record assumes that it does, as in `<partner id>-<run date>.csv.part01`.
  The other answer under consideration is `<partner id>-<run date>.part01`. @integration-lead decides. Affects R2 and R3.
````

### File: docs/adr/0021-one-export-file-per-run.md

````markdown
# Write one export file per partner and run, unless its size requires parts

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

We will write all orders of a partner and run into one export file, unless the size of the export requires splitting it
into parts.

### Rules

#### Export files

- **R1** (`export`). The export file of a partner and run is named `<partner id>-<run date>.csv`, except that, while
  ADR-0023 R2 binds the change, the parts of a split export take the names that ADR-0023 R2 gives them.
- **R2** (`export`). Each run writes exactly one export file per partner, whatever its size, except that, while
  ADR-0023 R1 binds the change, an export that ADR-0023 R1 splits is written as parts.
- **R3** (`export`). A run for a partner with no orders writes an export file with the header line only.

### Justification

The partners' load scripts expect one file (R2), and an empty file tells them the run happened (R3).
````

### Message to the user

I added ADR-0023 as `Proposed`. In ADR-0021, which is also still `Proposed`, I added exceptions to ADR-0021 R1 (file name) and ADR-0021 R2 (one file). I also updated its title, Decision sentence, and Related ADRs. Its filename is unchanged.

**Conflicts outside this branch**

- **Partner contract:** example/partner-contracts ADR-0007 R3 says a partner receives exactly one order file per night. It is `Accepted`, so the two rules contradict each other until the partner-relations team replaces it in their repository. The replacement needs to keep one file for exports of at most 2 GiB and allow parts above that. I listed this as a follow-up.
- **PR #152:** ADR-0024 R1 allows exactly one checksum file per partner, which contradicts ADR-0023 R3 for a split export. It needs an exception such as: "except that, while ADR-0023 R3 binds the change, an export that ADR-0023 R1 splits gets the checksum files of ADR-0023 R3."
- **PR #140:** it edits ADR-0021 too, so check for a merge conflict. Its new rule requires UTF-8 export files. If parts end at any byte, a part can cut a character in half and not be valid UTF-8 on its own.

**Questions**

1. Where should a part end (ADR-0023 O1)? A partner that loads each part separately needs line boundaries, and probably a header in each part.
2. Does `<export name>` include `.csv` (ADR-0023 O2)? I assumed it does. Both open points have to be settled before the record can be `Accepted`.
3. Should the checksum files be uploaded? ADR-0022 R1 covers "every export file", which does not clearly include a `.sha256` file or even a part. If partners should get both, ADR-0022 should say so.
4. Is the partners' cap 2147483648 bytes or 2147483647? I used your "at most 2 GiB", which allows 2147483648. A server that stops one byte earlier would reject a full part.
5. Is @integration-lead the right owner and approver for ADR-0023? I copied them from the neighboring records.
