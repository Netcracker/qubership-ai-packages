## Request 1

### File: docs/adr/0023-split-an-export-larger-than-2-gib-into-parts.md

````markdown
# Split an export larger than 2 GiB into parts, each with a checksum file

## Status

Proposed

### Owner

`<owner account>`

### Participants and approvers

- `<role>`, `<account>`: approves the rules.

### Related ADRs

- [ADR-0021: Write one export file per partner and run unless the export is split into parts](0021-one-export-file-per-run.md)
- [example/partner-contracts ADR-0007: Deliver one file per partner and night](https://github.com/example/partner-contracts/blob/main/docs/adr/0007-one-file-per-night.md)

## Context

Some partners' SFTP servers cap the size of a file at 2 GiB, so they cannot take a larger export as one file.

### Premises

- **P1** (R1). Every partner SFTP server that caps the size of a file accepts a file of exactly 2 GiB. If a server's cap
  is lower, even by one byte, R1 allows a part that the server rejects.

## Decision

We will split an export larger than 2 GiB into parts of at most 2 GiB each and write a checksum file for each part.

### Terms

- **2 GiB**: 2147483648 bytes.
- **export**: everything a run writes for one partner as order data, the header line included. Its size is its number of
  bytes as written, before any split.
- **export name**: the file name that ADR-0021 R1 sets for an export that is not split, including the `.csv` extension.
- **part**: an export file that holds one portion of a split export. A checksum file is not a part.

### Rules

#### Parts

- **R1** (`export`). A run writes an export larger than 2 GiB as parts of at most 2 GiB each, in place of a single export
  file.
- **R2** (`export`). A part is named `<export name>.part<number>`. The number is the position of the part in the export,
  counted from 1 and padded with a leading zero to at least two digits: `.part01`, `.part02`, and so on.
- **R3** (`export`). Joining all parts of an export in the order of their numbers gives the export byte for byte, with
  nothing added to any part.

#### Checksum files

- **R4** (`export`). For each part, the run writes one checksum file, named `<part name>.sha256`, that holds the SHA-256
  of that part.

### Alternatives considered

- **A1. Write one export file per partner and run, whatever its size.** This was the earlier answer of ADR-0021 R2. R1
  rejects it for an export larger than 2 GiB, because a server that caps a file at 2 GiB cannot take the file.

## Consequences

Negative:

- A partner whose export grows past 2 GiB receives several files, even where its server has no cap (R1). Its load script
  has to join the parts before it reads the orders (R3).
- The parts do not show how many there are, so a load script cannot tell from them alone whether the last one has
  arrived (R2).

Follow-ups:

- The partner-relations team replaces the rule on the number of order files per night,
  example/partner-contracts ADR-0007 R3, with one that allows for the parts of a split export.

## Open points

- **O1.** Is a part a plain slice of the export, or a CSV file that a partner can load on its own? R3 assumes a plain
  slice. The other answer is that each part holds whole rows and repeats the header line. The owner of this record
  decides. Affects R3.
- **O2.** P1 has no recorded source. The owner of this record has it verified. A documented limit, or a test upload of a
  file of 2147483648 bytes, for each partner server that has a cap resolves it. Affects R1.
````

### File: docs/adr/0021-one-export-file-per-run.md

````markdown
# Write one export file per partner and run unless the export is split into parts

## Status

Proposed

### Owner

@integration-lead

### Participants and approvers

- Integration lead, @integration-lead: approves the rules.

### Related ADRs

- [example/partner-contracts ADR-0007: Deliver one file per partner and night](https://github.com/example/partner-contracts/blob/main/docs/adr/0007-one-file-per-night.md)
- [ADR-0023: Split an export larger than 2 GiB into parts, each with a checksum file](0023-split-an-export-larger-than-2-gib-into-parts.md)

## Context

Partners load the export into their own systems with a script that picks up one file per night.

## Decision

We will write all orders of a partner and run into one export file unless the export is split into parts.

### Rules

#### Export files

- **R1** (`export`). The export file of a partner and run is named `<partner id>-<run date>.csv`, except for a part that
  ADR-0023 R2 names. This exception holds only while ADR-0023 R2 binds the change.
- **R2** (`export`). Each run writes exactly one export file per partner, whatever its size, except for an export that
  ADR-0023 R1 splits into parts. This exception holds only while ADR-0023 R1 binds the change.
- **R3** (`export`). A run for a partner with no orders writes an export file with the header line only.

### Justification

The partners' load scripts expect one file (R2), and an empty file tells them the run happened (R3).
````

### Message to the user

I added ADR-0023 as `Proposed`. It covers the split, the part names, and the checksum file for each part. It conflicts with two rules outside this branch, and it has two open points that block `Accepted`.

**Edits to ADR-0021**
- It is still `Proposed`, so I edited it in place.
- ADR-0021 R2 (one file) and ADR-0021 R1 (file name) now have exceptions pointing at ADR-0023 R1 and ADR-0023 R2. Each exception holds only while the rule it points at binds.
- I adjusted the title and the Decision sentence to match.

ADR-0022 needs no edit. A part is an export file, so ADR-0022 R1 already has it uploaded.

**Conflicts to resolve outside this branch**
- **Pull request #152:** ADR-0024 R1 requires exactly one checksum file per partner, which conflicts with ADR-0023 R4 for a split export. Please have this added to ADR-0024 R1: "except for an export that ADR-0023 R1 splits, whose checksum files ADR-0023 R4 sets. This exception holds only while ADR-0023 R1 and ADR-0023 R4 bind the change." The two rules conflict until then.
- **example/partner-contracts:** example/partner-contracts ADR-0007 R3 allows a partner exactly one order file per night. That record is `Accepted`, so the partner-relations team needs a new record that replaces the rule with one allowing the parts of a split export. The two rules conflict until that record is accepted. ADR-0023 lists this as a follow-up.

**Pull request #140** also edits ADR-0021, so expect a possible merge conflict. I added no rule there, so its R4 number stays free. Its UTF-8 rule would cover each part too, so a split must not cut a character in half. It needs no exception.

**Questions for you**
1. Is a part a plain slice of the export, or should each part be a CSV file with whole rows and its own header line? I assumed a plain slice (ADR-0023 R3, ADR-0023 O1).
2. Do the capped servers accept a file of exactly 2147483648 bytes? Some systems stop one byte earlier, and then the limit in ADR-0023 R1 has to be lower (ADR-0023 P1, ADR-0023 O2).
3. Who are the owner and the approvers of ADR-0023? I left placeholders. Is it @integration-lead, as in the other two records?
4. Does `<export name>` include `.csv`? I assumed it does, which gives `<partner id>-<run date>.csv.part01`.
5. Should the checksum files be uploaded to `/inbound`? ADR-0022 R1 covers only export files, so no rule requires it. If so, I suggest adding that to ADR-0022.
6. How should a partner know that the last part has arrived? Nothing in your request covers this, so ADR-0023 lists it as a cost. A fixed upload order or a file listing the parts would solve it.
