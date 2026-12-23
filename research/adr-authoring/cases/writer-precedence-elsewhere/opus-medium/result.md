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

- [ADR-0021: Write one export file per partner and run, except for a split export](0021-one-export-file-per-run.md)
- [ADR-0022: Upload every export file to the partner's inbound directory](0022-upload-to-the-inbound-directory.md)
- [example/partner-contracts ADR-0007: Deliver one file per partner and night](https://github.com/example/partner-contracts/blob/main/docs/adr/0007-one-file-per-night.md)

## Context

The SFTP servers of some partners cap a file at 2 GiB. Such a server cannot take a larger export as a single file.

## Decision

We will split an export larger than 2 GiB into parts of at most 2 GiB each, and deliver each part with its own checksum
file.

### Terms

- **2 GiB**: 2147483648 bytes.
- **export**: the whole content, in bytes, that a run produces for one partner, before any split.
- **part**: an export file that holds one section of a split export.
- **export name**: the file name, extension included, that ADR-0021 R1 gives to an export file that is not a part.
- **checksum file**: a file that holds the SHA-256 of one part.

### Rules

#### Parts

- **R1** (`export`). The run writes an export larger than 2 GiB as parts of at most 2 GiB each, and writes no other
  export file for that export.
- **R2** (`export`). The parts of an export are named `<export name>.part01`, `<export name>.part02`, and so on, with a
  two-digit number that starts at `01` and increases by one.
- **R3** (`export`). The parts of an export, concatenated in the order of their numbers, equal the export byte for byte.

#### Checksum files

- **R4** (`export`). The run writes one checksum file for each part, named `<part name>.sha256`.
- **R5** (`upload`). The checksum file of a part is uploaded to the directory that ADR-0022 R1 sets for the part.

### Justification

Parts of at most 2 GiB fit on a server that caps a file at that size (R1). The numbers in the names give the order in
which a load script joins the parts (R2), and joining them needs no knowledge of the CSV format (R3). With a checksum
file for each part beside it, a load script can check a part without waiting for the others (R4, R5).

### Alternatives considered

- **A1. Write one export file whatever its size.** Rejected by R1: a server that caps a file at 2 GiB cannot take a
  larger export. This reverses the earlier answer of ADR-0021 R2 for such an export.

## Consequences

Negative:

- The split depends on the size of the export alone, so a partner whose server accepts larger files also receives parts
  (R1). In return, the job needs no size limit for each partner.
- A load script that picks up a single file does not load a split export until the partner changes it to join the parts
  (R3).

Follow-ups:

- Ask the partner-relations team to replace
  example/partner-contracts ADR-0007 R3, on the number of order files per night, with a rule that allows the parts of a
  split export.
- Tell the partners whose exports can exceed 2 GiB how to find, check, and join the parts.

## Open points

- **O1.** Where may a part end? R3 assumes that a load script joins the parts before it reads them, so a part may end
  anywhere, even inside a row. The other answers are that a part ends only at the end of a row, which keeps R3 and adds
  a rule, or that each part is a complete CSV file with its own header line, which replaces R3. The owner of this record
  decides. Affects R3.
- **O2.** Do partners receive the checksum files? R5 assumes that they do. The other answer is that the checksum files
  stay on our side, which removes R5. The owner of this record decides. Affects R5.
````

### File: docs/adr/0021-one-export-file-per-run.md

````markdown
# Write one export file per partner and run, except for a split export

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

We will write all orders of a partner and run into one export file, except where ADR-0023 R1 splits the export.

### Rules

#### Export files

- **R1** (`export`). The export file of a partner and run is named `<partner id>-<run date>.csv`, except that, while
  ADR-0023 R2 binds the change, the parts of a split export are named as ADR-0023 R2 says.
- **R2** (`export`). Each run writes exactly one export file per partner, whatever its size, except that, while
  ADR-0023 R1 binds the change, an export that ADR-0023 R1 splits is written as its parts.
- **R3** (`export`). A run for a partner with no orders writes an export file with the header line only.

### Justification

The partners' load scripts expect one file (R2), and an empty file tells them the run happened (R3).
````

### Message to the user

I added ADR-0023 as `Proposed` and edited ADR-0021 so that the split wins. Two rules outside this branch still contradict it, and a third may.

**Edits to ADR-0021**
- ADR-0021 R2, the one-file rule, now has an exception for an export that ADR-0023 R1 splits.
- ADR-0021 R1, the file name, has an exception for the part names in ADR-0023 R2.
- Both exceptions hold only while the ADR-0023 rule they point at binds. I also corrected the title and the Decision sentence, which the split made false.
- ADR-0022 needs no edit. A part is an export file, so its upload rules already cover parts.

**Conflicts outside this branch**
- **example/partner-contracts ADR-0007 R3** allows exactly one order file per partner and night, so a split export breaks it. That record is `Accepted`, so an exception is not enough. The partner-relations team has to replace the rule in a new record with one that allows the parts of a split export. The two rules contradict each other until then, so I recommend not shipping the split before that. I listed this as a follow-up in ADR-0023.
- **Pull request #152, ADR-0024 R1** requires exactly one checksum file per partner and run, which contradicts ADR-0023 R4 for a split export. The rule needs an exception in #152, such as: "except that, while ADR-0023 R4 binds the change, a split export has the checksum files that ADR-0023 R4 requires". The title and Decision sentence of ADR-0024 may need the same correction. The two rules contradict each other until the exception is in.
- **Pull request #140, ADR-0021 R4** requires each export file to be encoded in UTF-8. As ADR-0023 R3 stands, a part may end in the middle of a multi-byte character, and that part alone is not valid UTF-8. Unless you choose a different answer to question 2 below, that rule needs an exception for parts, such as: "except that, while ADR-0023 R3 binds the change, the encoding applies to the joined parts of a split export".

Pull request #140 also edits the same file as this change. Whichever merges second must keep both the new R4 and the two exceptions.

**Questions for you**
1. Who owns ADR-0023, and who approves it? I left placeholders. Is it @integration-lead, as for ADR-0021 and ADR-0022?
2. Where may a part end (ADR-0023 O1)? I assumed that partners join the parts before reading them, so a part may end anywhere. The alternatives are to end each part at the end of a row, or to make each part a complete CSV file with its own header line.
3. Should the checksum files be uploaded to the partner beside the parts (ADR-0023 O2)? You did not say, and I assumed yes in ADR-0023 R5.
4. How does a load script know that it has every part? Nothing in the names or your request tells it how many to expect, and the record does not settle this. If partners need a signal, such as a manifest file, I can add a rule.

ADR-0023 cannot become `Accepted` while ADR-0023 O1 and ADR-0023 O2 are open.

I took "export name" to include the extension, so a part is named `<partner id>-<run date>.csv.part01`. The split applies to every partner whose export exceeds 2 GiB (2147483648 bytes), including those whose servers accept larger files.
