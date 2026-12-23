## Request 1

### File: docs/adr/0023-split-exports-larger-than-2-gib.md

````markdown
# Split an export larger than 2 GiB into parts, each with its own checksum file

## Status

Proposed

### Owner

`<GitHub account of the owner>`

### Participants and approvers

- `<role>`, `<GitHub account>`: approves the rules.

### Related ADRs

- [ADR-0021: Write one export file per partner and run, unless the export is split into parts](0021-one-export-file-per-run.md)
- [example/partner-contracts ADR-0007: Deliver one file per partner and night](https://github.com/example/partner-contracts/blob/main/docs/adr/0007-one-file-per-night.md)

## Context

The SFTP servers of some partners cap a file at 2 GiB, so these partners cannot take a larger export as one file.

## Decision

We will split an export larger than 2 GiB into parts of at most 2 GiB each, and write a checksum file for each part.

### Terms

- **export**: everything a run writes for one partner, the header line included and checksum files excluded. Its size is
  its length in bytes before any split.
- **2 GiB**: 2147483648 bytes.
- **part**: one of the export files that an export is split into.
- **export name**: the file name that ADR-0021 R1 gives an export written as one file, its `.csv` extension included.

### Rules

#### Parts

- **R1** (`export`). A run splits an export larger than 2 GiB into parts of at most 2 GiB each, and writes the parts
  instead of one export file.
- **R2** (`export`). The parts of an export are named `<export name>.part01`, `<export name>.part02`, and so on. The
  two-digit number starts at `01` and increases by one from each part to the next.
- **R3** (`export`). The parts of an export, concatenated in the order of their numbers, equal the export byte for byte.

#### Checksum files

- **R4** (`export`). For each part of an export, the run writes a checksum file named `<part name>.sha256` that holds
  the SHA-256 of that part.

### Justification

Parts of at most 2 GiB fit on the servers that cap a file at that size (R1). The numbers in the names give the order in
which a partner joins the parts (R2, R3). With a checksum file for each part, a partner can check each part on its own
and identify a damaged one (R4).

### Alternatives considered

- **A1. Write one export file, whatever its size.** Rejected by R1: a partner whose SFTP server caps a file at 2 GiB
  cannot take a larger export. This reverses the earlier answer of ADR-0021 R2 for exports larger than 2 GiB.

## Consequences

Negative:

- A partner whose load script picks up one file per night has to change the script before it can load a split export.
  This also affects partners whose servers accept larger files, because the split depends only on the size of the
  export (R1). In return, every partner gets the same file layout for an export of a given size.

Follow-ups:

- Ask the partner-relations team for a record that replaces example/partner-contracts ADR-0007 R3, on the number of
  order files per night, with a rule that allows the parts of a split export.

## Open points

- **O1.** Does the export name in the name of a part include the `.csv` extension? The rules assume that it does, as in
  `<partner id>-<run date>.csv.part01`. The other answer is `<partner id>-<run date>.part01`. The owner of this record
  decides. Affects R2 and R4.
- **O2.** What does a part contain? The rules assume that joining the parts restores the export, and leave open where
  the export is cut. The other answers are that each part also ends at the end of a row, or that each part is a complete
  CSV file that repeats the header line, which would replace R3. The owner of this record decides. Affects R3.
````

### File: docs/adr/0021-one-export-file-per-run.md

````markdown
# Write one export file per partner and run, unless the export is split into parts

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

We will write all orders of a partner and run into one export file, unless the export is split into parts under
ADR-0023 R1.

### Rules

#### Export files

- **R1** (`export`). The export file of a partner and run is named `<partner id>-<run date>.csv`, except that, only
  while ADR-0023 R2 binds the change, the parts of a split export take the part names of ADR-0023 R2.
- **R2** (`export`). Each run writes exactly one export file per partner, whatever its size, except that, only while
  ADR-0023 R1 binds the change, an export over the size limit of ADR-0023 R1 is written as parts.
- **R3** (`export`). A run for a partner with no orders writes an export file with the header line only.

### Justification

The partners' load scripts expect one file (R2), and an empty file tells them the run happened (R3).
````

### Message to the user

I added ADR-0023 as `Proposed`, with rules for the split, the part names, the content of the parts, and the checksum files. It conflicts with one rule in open pull request #152 and one in `example/partner-contracts`, and I can't fix either from this branch.

**Edits to ADR-0021**
- ADR-0021 is still `Proposed`, so I edited it in place.
- ADR-0021 R2, the one-file rule, now has an exception for exports that ADR-0023 R1 splits.
- ADR-0021 R1, the file name, now has an exception for the part names of ADR-0023 R2.
- Both exceptions hold only while the ADR-0023 rule they point at binds the change.
- I also corrected the title and the Decision sentence, which the exception made false, and linked ADR-0023.

**Conflicts to resolve elsewhere**
- **Pull request #152:** ADR-0024 R1 requires exactly one checksum file per partner, while ADR-0023 R4 requires one per part. The two rules contradict each other for a split export until ADR-0024 R1 gets an exception. I suggest adding this to it in #152: "except that, only while ADR-0023 R4 binds the change, a run that splits an export writes the checksum files of ADR-0023 R4 instead". The title and Decision sentence of ADR-0024 may need the same correction.
- **`example/partner-contracts`:** example/partner-contracts ADR-0007 R3 allows exactly one order file per night, which contradicts ADR-0023 R1 for a split export. That record is `Accepted`, so the partner-relations team needs a new record that replaces the rule. I listed this as a follow-up in ADR-0023.

**Pull request #140**
- It also edits ADR-0021, so expect a possible merge conflict. I left the number R4 free there for its UTF-8 rule.
- Parts are export files too, so once that rule binds, a cut must not fall inside a multi-byte character. ADR-0023 R3 allows for that.

**Questions**
1. Who owns ADR-0023, and who approves it? Both fields hold placeholders. Is it @integration-lead, as for ADR-0021 and ADR-0022?
2. Does `<export name>` include `.csv`? I assumed yes, which gives `<partner id>-<run date>.csv.part01` (ADR-0023 O1).
3. What should each part contain? I assumed that joining the parts restores the export byte for byte. The alternatives are parts that also end at a row end, or complete CSV files that each repeat the header (ADR-0023 O2).
4. Should the checksum files be uploaded to `/inbound` too? ADR-0022 R1 covers only export files, so the parts are uploaded but no rule covers their checksum files. If yes, I suggest extending ADR-0022 R1.
5. Do the partners' servers accept a file of exactly 2 GiB (2147483648 bytes)? Your wording allows that size, but some systems stop one byte short of it. If any of these servers do, the limit in ADR-0023 R1 has to be lower.
6. How will a partner know that the last part has arrived? The part names don't give the total, so a load script could start too early. Should the record settle this?

ADR-0023 can't move to `Accepted` until ADR-0023 O1 and ADR-0023 O2 are settled.
