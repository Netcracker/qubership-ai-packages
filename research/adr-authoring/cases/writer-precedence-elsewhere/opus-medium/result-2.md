## Request 1

### File: docs/adr/0023-split-exports-larger-than-2-gib.md

````markdown
# Split an export larger than 2 GiB into parts, each with its own checksum file

## Status

Proposed

### Owner

`<owner>`

### Participants and approvers

- `<role>`, `<account>`: approves the rules.

### Related ADRs

- [ADR-0021: Write one export file per partner and run, unless the export is split](0021-one-export-file-per-run.md)
- [example/partner-contracts ADR-0007: Deliver one file per partner and night](https://github.com/example/partner-contracts/blob/main/docs/adr/0007-one-file-per-night.md)

## Context

Some partners' SFTP servers cap a file at 2 GiB, so these partners cannot take a larger export as one file.

### Premises

- **P1** (R1). An SFTP server that caps a file at 2 GiB accepts a file of exactly 2147483648 bytes. If a server stops
  one byte earlier, at 2147483647 bytes, the upload of a part of the maximum size fails.
- **P2** (R1, R2, R5). The load script of a partner that receives a split export picks up every part, and only after all
  parts have arrived. If it does not, the partner loads some of the night's orders and misses the rest.

## Decision

We will split an export larger than 2 GiB into numbered parts of at most 2 GiB each, and deliver each part with its own
checksum file.

### Terms

- **export**: the complete content that a run produces for one partner, header line included.
- **export name**: the file name that ADR-0021 R1 gives an export that is not split, extension included.
- **part**: an export file that holds one of the consecutive pieces of a split export.
- **part name**: the file name that R2 gives a part.

### Rules

#### Parts

- **R1** (`export`). A run writes an export larger than 2 GiB (2147483648 bytes) only as parts, each of at most 2 GiB
  (2147483648 bytes).
- **R2** (`export`). The parts of an export are named `<export name>.part01`, `<export name>.part02`, and so on, in the
  order of their content, with the part number zero-padded to at least two digits.
- **R3** (`export`). The parts of an export, concatenated in ascending order of part number, are byte for byte equal to
  the export.

#### Checksum files

- **R4** (`export`). For each part, the run writes one checksum file named `<part name>.sha256`, which holds the SHA-256
  of that part.
- **R5** (`upload`). The checksum file of a part is uploaded to the same directory as the part.

### Alternatives considered

- **A1. Write one export file whatever its size.** This was the earlier answer of ADR-0021, and R1 rejects it. A server
  that caps a file at 2 GiB cannot take a larger export in that form.

## Consequences

Negative:

- A partner whose server has no 2 GiB cap also receives parts once its export is larger than 2 GiB (R1), so its load
  script has to handle them too. In return, the job needs no size setting per partner.

Follow-ups:

- Replace example/partner-contracts ADR-0007 R3, on the number of order files per night, with a rule that allows the
  parts of a split export. The partner-relations team owns that record.

## Open points

- **O1.** Is P1 true for every partner whose server caps a file at 2 GiB? The owner of this record verifies it. The cap
  in bytes from each such partner, or a test upload of a file of 2147483648 bytes, resolves it.
- **O2.** Is P2 true for every partner whose export can exceed 2 GiB? The owner of this record verifies it. A
  confirmation from each such partner that its load script picks up all parts, and how it detects the last one, resolves
  it.
- **O3.** Where may an export be cut? R3 assumes that a partner joins the parts before loading them, so a cut may fall
  anywhere, even inside a line. The alternatives are that every part ends at the end of a line, or that every part is
  also a complete CSV file that repeats the header line, which would change R3. The owner of this record decides.
- **O4.** Are the checksum files delivered to the partner? R5 assumes that they are. The alternative is to keep them on
  the job's side, which would remove R5. The owner of this record decides.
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

- [ADR-0023: Split an export larger than 2 GiB into parts, each with its own checksum file](0023-split-exports-larger-than-2-gib.md)
- [example/partner-contracts ADR-0007: Deliver one file per partner and night](https://github.com/example/partner-contracts/blob/main/docs/adr/0007-one-file-per-night.md)

## Context

Partners load the export into their own systems with a script that picks up one file per night.

## Decision

We will write all orders of a partner and run into one export file, unless the export is split into parts.

### Rules

#### Export files

- **R1** (`export`). The export file of a partner and run is named `<partner id>-<run date>.csv`, except for the export
  files that ADR-0023 R2 names. This exception holds only while ADR-0023 R2 binds the change.
- **R2** (`export`). Each run writes exactly one export file per partner, whatever its size, except where
  ADR-0023 R1 splits the export. This exception holds only while ADR-0023 R1 binds the change.
- **R3** (`export`). A run for a partner with no orders writes an export file with the header line only.

### Justification

The partners' load scripts expect one file (R2), and an empty file tells them the run happened (R3).
````

### Message to the user

I added ADR-0023 as `Proposed`: exports larger than 2 GiB are split into parts, and each part has its own checksum file. It can't be accepted until its four open points are settled, and it conflicts with two rules outside this branch.

**Edits to ADR-0021**

It is still `Proposed`, so I edited it in place:
- ADR-0021 R2 (one file) and ADR-0021 R1 (file name) now have exceptions pointing at ADR-0023 R1 and ADR-0023 R2. Each exception applies only while the rule it points at binds.
- I corrected its title and Decision sentence to match.

ADR-0022 needs no edit, because parts are export files and ADR-0022 R1 already covers their upload.

**Conflicts outside this branch**

- **example/partner-contracts ADR-0007 R3** allows exactly one order file per night. That record is `Accepted`, so the partner-relations team has to replace the rule in a new record. It could read: "A partner receives exactly one order file per night, except that an export split under example/order-export ADR-0023 R1 arrives as its parts." The rules conflict until then, so I suggest getting that team's agreement before you accept ADR-0023. I listed this as a follow-up in the record.
- **ADR-0024 R1 in PR #152** requires exactly one checksum file per partner, which conflicts with ADR-0023 R4. That PR needs this exception: "except for an export that ADR-0023 R1 splits, whose checksum files ADR-0023 R4 decides. This exception holds only while ADR-0023 R4 binds the change." Its title and Decision sentence may need the same correction.

**PR #140**

- It edits ADR-0021 too, so expect a possible merge conflict. I left the number R4 free for its UTF-8 rule.
- That rule would also apply to each part, and a cut inside a multi-byte character would break it. Either parts end at a line end (question 4), or the rule should cover the export as a whole.

**Questions**

1. Who owns ADR-0023, and who approves it? I left placeholders. Should partner-relations be an approver?
2. Do the capped servers accept a file of exactly 2 GiB (2147483648 bytes)? Some systems stop one byte earlier, and the maximum part size would then have to be smaller (ADR-0023 O1).
3. Can the affected partners' load scripts pick up several parts and tell when the last one has arrived? ADR-0021 says they pick up one file per night (ADR-0023 O2).
4. Do partners join the parts before loading them? I assumed so, which lets a cut fall anywhere. The alternatives are to end each part at a line end, or to make each part a complete CSV file with its own header (ADR-0023 O3).
5. Should the checksum files be uploaded next to the parts? You didn't say, so I assumed yes and added ADR-0023 R5 (ADR-0023 O4).
6. Does `<export name>` include `.csv`? I assumed so, which gives `<partner id>-<run date>.csv.part01` and `<partner id>-<run date>.csv.part01.sha256`.
