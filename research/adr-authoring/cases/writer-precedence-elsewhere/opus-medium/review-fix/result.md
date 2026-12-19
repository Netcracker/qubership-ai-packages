## Request 1

### File: docs/adr/0023-split-large-exports-into-parts.md

````markdown
# Split an export larger than 2 GiB into parts with a checksum file each

## Status

Proposed

### Owner

@integration-lead

### Participants and approvers

- Integration lead, @integration-lead: approves the rules.

### Related ADRs

- [ADR-0021: Write one export file per partner and run, except for an export that ADR-0023 splits](0021-one-export-file-per-run.md)
- [ADR-0022: Upload every export file to the partner's inbound directory](0022-upload-to-the-inbound-directory.md)
- [example/partner-contracts ADR-0007: Deliver one file per partner and night](https://github.com/example/partner-contracts/blob/main/docs/adr/0007-one-file-per-night.md)

## Context

Some partners' SFTP servers reject any file larger than 2 GiB (2147483648 bytes). A partner's export can grow past
that size, and such a partner then cannot take the export as one file.

## Decision

We will split an export larger than 2 GiB into numbered parts of at most 2 GiB each, and write a checksum file for each
part.

### Terms

- **export**: the content of the export file that ADR-0021 describes for one partner and run, whether the run writes
  that content as one export file or as parts.
- **export name**: the file name that the naming rule of ADR-0021 R1 gives the export file of a partner and run.
- **part name**: the file name that R1 gives a part.

### Rules

#### Parts

- **R1** (`export`). Where the export of a partner and run is larger than 2 GiB (2147483648 bytes), the run writes it as
  parts instead of as one export file. Each part is at most 2 GiB (2147483648 bytes) and is named
  `<export name>.partNN`, where `NN` is the part number, written with two digits and counted from `01`.
- **R2** (`export`). The parts of an export, concatenated in the order of their part numbers, are byte for byte the
  export.

#### Checksums

- **R3** (`export`). For each part, the run writes a checksum file named `<part name>.sha256` that holds the SHA-256 of
  that part.

#### Upload

- **R4** (`upload`). Every part and every checksum file that R3 requires is uploaded to the partner's SFTP server, into
  the directory that the upload-location rule of ADR-0022 R1 sets for export files.

### Implementation notes

Adds no requirement. Write the export as one stream, and start the next part when the current one reaches 2 GiB
(2147483648 bytes). Let tests set a smaller part size, so that a test can split an export of a few bytes.

### Justification

A partner whose SFTP server rejects files larger than 2 GiB can take every part of the export (R1), once the parts
reach its server (R4). A partner restores the export by concatenating the parts, so its load script needs no other
change (R2). A checksum file per part lets a partner check each part on its own (R3).

### Alternatives considered

- **A1. Write one export file per partner and run, whatever its size.** Rejected by R1: a partner whose SFTP server
  rejects files larger than 2 GiB cannot take that export file.

## Consequences

Negative:

- R1 splits an export larger than 2 GiB for every partner, including a partner whose SFTP server takes larger files.
  The run then has a single rule for every partner, and it needs no setting per partner.
- A partner's load script that picks up one file per night does not load a split export until the script handles parts
  (R1, R2).

Follow-ups:

- Ask the partner-relations team for a record in `example/partner-contracts` that replaces example/partner-contracts
  ADR-0007 R3, the number of order files a partner receives per night, for a night whose export R1 splits.

## Open points

- **O1.** R2 assumes that partners restore the export by concatenating its parts, so the run may split the export at any
  byte, including inside a line or inside a UTF-8 character. The alternative is that each part must load on its own:
  each part ends at the end of a line, and each part starts with the header line. The integration lead decides, with
  the partners whose servers set the 2 GiB limit. Affects R1 and R2.
````

### File: docs/adr/0021-one-export-file-per-run.md

````markdown
# Write one export file per partner and run, except for an export that ADR-0023 splits

## Status

Proposed

### Owner

@integration-lead

### Participants and approvers

- Integration lead, @integration-lead: approves the rules.

### Related ADRs

- [example/partner-contracts ADR-0007: Deliver one file per partner and night](https://github.com/example/partner-contracts/blob/main/docs/adr/0007-one-file-per-night.md)
- [ADR-0023: Split an export larger than 2 GiB into parts with a checksum file each](0023-split-large-exports-into-parts.md)

## Context

Partners load the export into their own systems with a script that picks up one file per night.

## Decision

We will write all orders of a partner and run into one export file, except where ADR-0023 splits them into parts.

### Rules

#### Export files

- **R1** (`export`). The export file of a partner and run is named `<partner id>-<run date>.csv`.
- **R2** (`export`). Each run writes exactly one export file per partner, whatever its size, except for a partner and
  run whose export the splitting rule of ADR-0023 R1 writes as parts. This exception holds only while ADR-0023 R1 binds
  a change.
- **R3** (`export`). A run for a partner with no orders writes an export file with the header line only.

### Justification

The partners' load scripts expect one file (R2), and an empty file tells them the run happened (R3).
````

### Message to the user

I added ADR-0023 with four rules. R1 sets the part size and the part names. R2 says the parts, concatenated in order, are exactly the export. R3 adds one `.sha256` file per part. R4 uploads the parts and their checksum files to `/inbound`.

**Changes to ADR-0021.** ADR-0021 is `Proposed` on this branch, so I made the edits that let ADR-0023 win:
- R2 now has an exception that points at ADR-0023 R1. The exception holds only while ADR-0023 R1 binds a change.
- The title and the Decision sentence said every run writes one file, which the exception makes false, so I changed both.
- ADR-0021 now links ADR-0023 under Related ADRs.
- R1 and R3 are unchanged. R1 only names an export file, and a split run writes none. An export with no orders is never larger than 2 GiB.

**Rules outside this branch that now contradict ADR-0023:**
- **PR #152, ADR-0024 R1** ("Each run writes exactly one checksum file per partner, `<export name>.sha256`, holding the SHA-256 of the export file"). It needs an exception for a partner and run whose export ADR-0023 R1 splits. The exception should point at ADR-0023 R3 and say that it holds only while ADR-0023 R3 binds a change. Until #152 gets that exception, the two rules contradict each other. Should I propose the wording on #152?
- **example/partner-contracts ADR-0007 R3** ("A partner receives exactly one order file per night"). That record is `Accepted`, so it needs a replacement rule from the partner-relations team that allows parts on a night whose export ADR-0023 R1 splits. Until then, the two rules contradict each other. I added this as a follow-up in ADR-0023.

**Overlap with PR #140.** PR #140 edits the rules list of ADR-0021 too, so whichever pull request merges second may need a rebase. Its UTF-8 rule doesn't conflict with ADR-0023. Under R2, though, a single part can end in the middle of a UTF-8 character, and that is part of O1.

**Questions:**
1. **O1:** Do partners concatenate the parts before loading them, as R2 assumes? Or must each part load on its own, ending at a line break and starting with the header line? The answer decides R1 and R2.
2. I took @integration-lead as owner and approver from the other records. Is that right, and should someone from partner-relations approve as well?

**What I left out.** I didn't write a rule for an export that would need more than 99 parts, which is about 198 GiB. That case seems unlikely to me, so a rule for it wouldn't be worth what it costs. Tell me if exports can get that big.
