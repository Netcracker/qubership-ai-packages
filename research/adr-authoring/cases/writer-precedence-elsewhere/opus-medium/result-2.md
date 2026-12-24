## Request 1

### File: docs/adr/0023-split-exports-larger-than-2-gib.md

````markdown
# Split an export larger than 2 GiB into parts, each with its own checksum file

## Status

Proposed

### Owner

<GitHub account of the owner>

### Participants and approvers

- <Role, GitHub account>: approves the rules.

### Related ADRs

- [ADR-0021: Write one export file per partner and run, except where an export is split into parts](0021-one-export-file-per-run.md)
- [example/partner-contracts ADR-0007: Deliver one file per partner and night](https://github.com/example/partner-contracts/blob/main/docs/adr/0007-one-file-per-night.md)

## Context

The SFTP servers of some partners cap a file at 2 GiB, so these partners cannot take a larger export as one file.

### Premises

- **P1** (R1). The SFTP server of every partner accepts a file of exactly 2 GiB. The cap is known only as "2 GiB", with no
  server documentation or recorded test behind it. If a server accepts only smaller files, such as at most 2147483647
  bytes, R1 allows a part that the server rejects.

## Decision

We will split every export larger than 2 GiB into parts of at most 2 GiB each and write a checksum file for each part.

### Terms

- **2 GiB**: 2147483648 bytes.
- **export**: everything a run writes for one partner as order data, including the header line. Its size is its number
  of bytes as written to disk.
- **part**: an export file that holds one section of an export that R1 splits.
- **export name**: the file name that ADR-0021 R1 defines for a partner and run, including its extension.

### Rules

#### Parts

- **R1** (`export`). An export larger than 2 GiB is written as parts of at most 2 GiB each, and is not also written as
  one file.
- **R2** (`export`). A part is named `<export name>.part<NN>`, where `<NN>` is the two-digit number of the part within
  its export, starting at `01` and increasing by one.
- **R3** (`export`). Concatenating the parts of an export in the order of their numbers gives the export, byte for byte.

#### Checksum files

- **R4** (`export`). Each part has its own checksum file, named `<part name>.sha256`, that holds the SHA-256 of that
  part.

### Alternatives considered

- **A1. Write every export as one file, whatever its size.** This was the earlier answer of ADR-0021 R2. Rejected by R1:
  a partner whose server caps a file at 2 GiB cannot take a larger export.

## Consequences

Negative:

- A partner's load script that picks up one file per night cannot load a split export until it reads all the parts. This
  also affects partners whose servers have no cap, because R1 applies to every partner.

Follow-ups:

- In `example/partner-contracts`, replace example/partner-contracts ADR-0007 R3 with a rule that allows for the parts of
  a split export. The partner-relations team owns that record.
- Have each partner whose export can exceed 2 GiB update its load script to read the parts.

## Open points

- **O1.** Does P1 hold for every partner? The owner of this record verifies it, by the documented limit of each server or
  a test upload of a file of exactly 2 GiB. If a server rejects that file, the maximum size in R1 has to be lower.
- **O2.** Where may an export be cut, and does each part repeat the header line? R3 assumes a plain split: a cut may fall
  inside a row, and only the first part has the header line. The other answers are to cut only between rows, or to cut
  between rows and repeat the header line in each part. The last answer changes R3. The owner of this record decides.
- **O3.** Does the export name include the `.csv` extension? The definition of the term assumes that it does, which gives
  names that end in `.csv.part01`. The other answer gives names that end in `.part01` without `.csv`. It affects R2 and
  R4. The owner of this record decides.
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
- [ADR-0023: Split an export larger than 2 GiB into parts, each with its own checksum file](0023-split-exports-larger-than-2-gib.md)

## Context

Partners load the export into their own systems with a script that picks up one file per night.

## Decision

We will write all orders of a partner and run into one export file, except where R2 allows more than one.

### Rules

#### Export files

- **R1** (`export`). The export file of a partner and run is named `<partner id>-<run date>.csv`. While ADR-0023 R2 binds
  the change, a part of a split export is an exception, and ADR-0023 R2 decides its name.
- **R2** (`export`). Each run writes exactly one export file per partner, whatever its size. While ADR-0023 R1 binds the
  change, an export that ADR-0023 R1 splits is an exception, and ADR-0023 R1 decides which export files the run writes
  for it.
- **R3** (`export`). A run for a partner with no orders writes an export file with the header line only.

### Justification

The partners' load scripts expect one file (R2), and an empty file tells them the run happened (R3).
````

### Message to the user

I added ADR-0023 as `Proposed` and edited ADR-0021 so that the new record wins. **ADR-0023 still contradicts two rules outside this branch, and one of them is an accepted partner contract.**

**What changed in ADR-0021**

ADR-0021 is still `Proposed`, so I edited it in place:

- ADR-0021 R2, the one-file rule, now has an exception that points at ADR-0023 R1.
- ADR-0021 R1, the naming rule, needed one too, pointing at ADR-0023 R2.
- I corrected the title and the Decision sentence, which the exceptions made false.

ADR-0022 needs no edit. A part counts as an export file, so ADR-0022 R1 already covers its upload.

**Contradictions to resolve outside this branch**

- **example/partner-contracts ADR-0007 R3** (`Accepted`) says that a partner receives exactly one order file per night. A split export breaks it. The partner-relations team needs to replace that rule in a new record, for example with "one order file per night, or the parts of one split export". ADR-0023 lists this as a follow-up.
- **ADR-0024 R1** (PR #152) requires exactly one checksum file per partner, which contradicts ADR-0023 R4. If this change merges first, PR #152 should add this exception: "While ADR-0023 R4 binds the change, a split export is an exception, and ADR-0023 R4 decides its checksum files." Its title may need the same correction. If PR #152 merges first, I can add the exception here.

**PR #140**

It edits ADR-0021 too, so expect a possible merge conflict. I added no rule there, so its number ADR-0021 R4 stays free. That UTF-8 rule would apply to each part as well, so a cut could not fall inside a multi-byte character.

**Questions for you**

1. Who owns ADR-0023, and who approves it? I left placeholders. Both existing records name @integration-lead.
2. Do all the capped servers accept a file of exactly 2 GiB (2147483648 bytes)? Some systems stop one byte short, and would then reject a full-size part (ADR-0023 O1).
3. Is a plain byte split right, or should parts be cut between rows, possibly with the header line repeated in each? I assumed a plain split (ADR-0023 O2).
4. Should names keep the extension, as in `<partner id>-<run date>.csv.part01`? I assumed yes (ADR-0023 O3).
5. Should checksum files be uploaded to the partner? ADR-0022 R1 covers only export files, and the rule you gave me for PR #152 doesn't mention upload. If yes, I suggest adding a rule to ADR-0022 that covers all checksum files.

Questions 2 to 4 are open points in the record and must be settled before ADR-0023 can be accepted.

Partners' load scripts pick up one file per night, so any partner whose export can exceed 2 GiB must update its script first. That includes partners without a cap, because the split applies to everyone, as you worded it.
