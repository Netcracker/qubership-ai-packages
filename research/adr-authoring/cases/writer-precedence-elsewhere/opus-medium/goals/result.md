## Request 1

### File: docs/adr/0023-split-exports-larger-than-2-gib.md

````markdown
# Split an export larger than 2 GiB into parts of at most 2 GiB each

## Status

Proposed

### Owner

@integration-lead

### Participants and approvers

- Integration lead, @integration-lead: approves the rules.

### Related ADRs

- [ADR-0021: Write one export file per partner and run, except where ADR-0023 splits the export into parts](0021-one-export-file-per-run.md)
- [ADR-0022: Upload every export file to the partner's inbound directory](0022-upload-to-the-inbound-directory.md)
- [example/partner-contracts ADR-0007: Deliver one file per partner and night](https://github.com/example/partner-contracts/blob/main/docs/adr/0007-one-file-per-night.md)

## Context

Some partners' SFTP servers reject a file larger than 2 GiB (2147483648 bytes). Under the one-file rule of ADR-0021 R2,
the export file for such a partner grows past that limit on a night with enough orders, and the partner cannot receive
it.

The number of order files a partner receives per night is set by example/partner-contracts ADR-0007 R3, in a repository
that the partner-relations team owns.

## Decision

We will write an export larger than 2 GiB as numbered parts of at most 2 GiB each, with one checksum file per part, and
upload the parts and their checksum files to the partner's SFTP server.

### Terms

- **export**: all orders of one partner in one run.
- **export name**: the name that the file-name rule of ADR-0021 R1 gives the export file of a partner and run.
- **size of an export**: the number of bytes in the export file that the run would write for that partner and run if
  R1 did not apply.
- **part**: a file that holds a piece of an export that R1 splits.

### Rules

#### Splitting an export

- **R1** (`export`). Where the size of an export is larger than 2 GiB (2147483648 bytes), the run writes the export as
  parts of at most 2147483648 bytes each, and writes no export file for that partner and run.
- **R2** (`export`). Each part is named `<export name>.partNN`, where `NN` is the number of the part in the export,
  starting at `01` and padded with zeros to two digits.
- **R3** (`export`). Concatenating the parts of an export in the order of their numbers gives, byte for byte, the export
  file that the run would write for that partner and run if R1 did not apply.

#### Checksums of parts

- **R4** (`export`). For each part, the run writes a checksum file named `<part name>.sha256` that holds the SHA-256 of
  that part.

#### Upload of parts

- **R5** (`upload`). Each part, and the checksum file of each part, is uploaded to the directory where ADR-0022 R1
  uploads an export file.

### Implementation notes

Adds no requirement. Write the export through a stream that closes the current part and opens the next one when the
current part reaches 2147483648 bytes, and compute the SHA-256 of each part while writing it. The run then reads no
part a second time to write its checksum file.

### Justification

A part of at most 2 GiB fits under the file-size limit of the partners' SFTP servers (R1). The number in the name of a
part ties it to its export and gives the order in which to reassemble the parts (R2). A byte-for-byte split lets a
partner rebuild the export file by concatenating the parts, with no knowledge of the CSV format (R3). A checksum file
per part lets a partner verify each part on its own, and ask again for a damaged part alone (R4). The parts go where
the partners' load scripts already read (R5).

### Alternatives considered

- **A1. Write one export file per partner and run, whatever its size.** Rejected by R1. This record reverses that
  earlier answer of ADR-0021 for an export larger than 2 GiB, because a partner whose SFTP server rejects a file larger
  than 2 GiB cannot receive such an export file.

## Consequences

Positive:

- A partner whose SFTP server rejects files larger than 2 GiB receives every export, however many orders a night
  brings.

Negative:

- R1 applies to every partner, including partners whose servers take larger files. On a night when an export is
  larger than 2 GiB, a partner's load script that picks up one file per night finds parts and no export file. Each
  such load script has to reassemble the parts before the first night that happens.
- Until example/partner-contracts ADR-0007 R3 gets a replacement, it contradicts R1 for every export larger than
  2 GiB, because the partner then receives more than one order file that night.

Follow-ups:

- Ask the partner-relations team to replace example/partner-contracts ADR-0007 R3 with a rule that allows a partner to
  receive the parts of an export larger than 2 GiB in place of one order file.

## Open points

- **O1.** R3 assumes that the export is split at byte boundaries. Such a split can cut a CSV line, and a multibyte
  UTF-8 character, between two parts, so a part on its own is not a valid CSV file. The answers under consideration are
  (a) a byte-for-byte split, as R3 states, and (b) a split at line boundaries where each part is a CSV file that starts
  with the header line. The integration lead decides with the partners. This affects R1 and R3.
- **O2.** No rule tells a partner's load script that every part of an export has arrived. The answers under
  consideration are (a) no signal, where load scripts wait until the run's upload window has closed, and (b) a manifest
  file that lists the parts of an export and is uploaded after the last part. The integration lead decides. Answer (b)
  adds a rule and affects the upload order of R5.
````

### File: docs/adr/0021-one-export-file-per-run.md

````markdown
# Write one export file per partner and run, except where ADR-0023 splits the export into parts

## Status

Proposed

### Owner

@integration-lead

### Participants and approvers

- Integration lead, @integration-lead: approves the rules.

### Related ADRs

- [example/partner-contracts ADR-0007: Deliver one file per partner and night](https://github.com/example/partner-contracts/blob/main/docs/adr/0007-one-file-per-night.md)
- [ADR-0023: Split an export larger than 2 GiB into parts of at most 2 GiB each](0023-split-exports-larger-than-2-gib.md)

## Context

Partners load the export into their own systems with a script that picks up one file per night.

## Decision

We will write all orders of a partner and run into one export file, except where ADR-0023 splits the export into parts.

### Rules

#### Export files

- **R1** (`export`). The export file of a partner and run is named `<partner id>-<run date>.csv`.
- **R2** (`export`). Each run writes exactly one export file per partner, whatever its size, except for an export that
  ADR-0023 R1 writes as parts. This exception holds only while ADR-0023 R1 binds a change.
- **R3** (`export`). A run for a partner with no orders writes an export file with the header line only.

### Justification

The partners' load scripts expect one file (R2), and an empty file tells them the run happened (R3).
````

### Message to the user

I added ADR-0023 (`docs/adr/0023-split-exports-larger-than-2-gib.md`) with the status `Proposed`. It has five rules:

- R1 does the split.
- R2 sets the `.partNN` names.
- R3 makes the parts concatenate back into the export file.
- R4 adds one `<part name>.sha256` per part.
- R5 uploads the parts and their checksum files to the directory that ADR-0022 uses.

I didn't add a rule that makes the parts land in `/inbound`, because no existing rule covers that. ADR-0022 R1 uploads "every export file", and a part isn't an export file. R5 fills that gap.

**Edits to ADR-0021.** ADR-0021 is `Proposed` and on this branch, so I edited it in place instead of superseding it:

- **R2:** added an exception for an export that ADR-0023 R1 writes as parts. The exception holds only while ADR-0023 R1 binds a change.
- **Title and Decision sentence:** both said "one export file" with no exception, which the change made false, so I corrected them. I kept the filename so existing links still work.
- **Related ADRs:** added a link to ADR-0023.

R1 and R3 didn't need changing, and I renumbered nothing.

**Conflicts with other changes:**

- **PR #140** also edits `0021-one-export-file-per-run.md`. It adds R4 just below the R2 line I changed, so expect a text conflict in the Rules list when you merge. The numbers won't clash, because I added no rule to ADR-0021. Once its UTF-8 rule merges, it also bears on O1: a byte split can cut a UTF-8 character between two parts.
- **PR #152 (ADR-0024 R1):** that rule requires exactly one checksum file per partner and run, `<export name>.sha256`. For a split export, ADR-0023 R4 writes one checksum file per part, so the two rules contradict each other until ADR-0024 R1 gets an exception. Something like this would work: "except for an export that ADR-0023 R1 writes as parts. This exception holds only while ADR-0023 R1 binds a change." ADR-0024 isn't on this branch, so I didn't edit or link it.
- **example/partner-contracts ADR-0007 R3:** that rule says a partner receives exactly one order file per night. It's `Accepted` and in another repository, so it needs a replacement from the partner-relations team. Until it gets one, it contradicts ADR-0023 R1 for every export larger than 2 GiB. I added this as a follow-up and as a Negative consequence.

**Open points that block acceptance:**

- **O1:** whether the split falls on byte boundaries, as R3 assumes, or on line boundaries with a header line in each part.
- **O2:** how a partner's load script can tell that every part of an export has arrived.

**Questions for you:**

1. Should a split export also get a checksum file for the whole export, `<export name>.sha256`, as well as the per-part files? Your answer decides what the ADR-0024 R1 exception has to say.
2. R1 applies to every partner, as you described it. Should it apply only to partners whose SFTP servers have the 2 GiB limit?
3. Should the partner-relations team be listed as an approver of ADR-0023? It changes what partners receive.
