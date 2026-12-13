## Request 1

### File: docs/adr/0023-split-exports-larger-than-2-gib.md

````markdown
# Split an export larger than 2 GiB into numbered parts of at most 2 GiB

## Status

Proposed

### Owner

@integration-lead

### Participants and approvers

- Integration lead, @integration-lead: approves the rules.

### Related ADRs

- [ADR-0021: Write one export file per partner and run, except where ADR-0023 splits it](0021-one-export-file-per-run.md)
- [ADR-0022: Upload every export file to the partner's inbound directory](0022-upload-to-the-inbound-directory.md)
- [example/partner-contracts ADR-0007: Deliver one file per partner and night](https://github.com/example/partner-contracts/blob/main/docs/adr/0007-one-file-per-night.md)

## Context

Some partners' SFTP servers reject a file larger than 2 GiB (2147483648 bytes). The export of a partner with many
orders can be larger than that. In that case the upload fails, and the partner gets no orders for the night.

Partners load the export into their own systems with a script that picks up one file per night.

## Decision

We will write an export larger than 2 GiB as numbered parts of at most 2 GiB each, and give each part its own checksum
file.

### Terms

- **export**: the content of the export file that a run writes for one partner under ADR-0021, whether the run writes
  it as one file or as parts.
- **export name**: the file name that the naming rule ADR-0021 R1 gives the export file of a partner and run.
- **part**: a file that R1 has a run write for an export larger than 2 GiB.
- **part name**: the file name of a part, as R2 sets it.

### Rules

#### Parts

- **R1** (`export`). A run writes an export larger than 2 GiB (2147483648 bytes) as parts of at most 2147483648 bytes
  each, and writes no export file for that export. The parts, concatenated in the order of their numbers, hold exactly
  the bytes of the export.
- **R2** (`export`). The parts of an export are named `<export name>.part01`, `<export name>.part02`, and so on. The
  numbers start at `01`, go up by one, and have two digits.

#### Checksums

- **R3** (`export`). For each part, the run writes a checksum file named `<part name>.sha256` that holds the SHA-256 of
  that part. For an export that the run writes as parts, the run writes no other checksum file.

#### Upload

- **R4** (`upload`). Each part, and the checksum file of each part, is uploaded to the partner's SFTP server in the
  directory and in the way that ADR-0022 R1 and R2 require for an export file.

### Implementation notes

Adds no requirement. Split the export while you write it, not afterward. Count the bytes written to the current part,
and start the next part before a write would take the current part past 2147483648 bytes. Compute the SHA-256 of each
part from the same stream of bytes, so that the run reads each part only once.

### Justification

A partner whose SFTP server caps a file at 2 GiB can take every part of the export (R1). Because the parts concatenate
to the exact bytes of the export, a partner can rebuild the export with one command and load it with the script it
already has (R1). With two-digit numbers, a directory listing sorted by name lists the parts in the order they
concatenate (R2). A checksum file per part lets a partner check each part when it arrives and find which part is
damaged (R3). Uploading the parts the same way as an export file keeps a load script from reading a part whose upload
has not completed (R4).

### Alternatives considered

- **A1. Write one export file per partner and run, whatever its size.** Rejected by R1: a partner whose SFTP server
  caps a file at 2 GiB cannot take the file.
- **A2. Compress the export file so that it stays under 2 GiB.** A compressed export can still be larger than 2 GiB,
  and the partners' load scripts read plain CSV.

## Consequences

Negative:

- A partner whose export is larger than 2 GiB receives several files in one night. Its load script has to concatenate
  the parts before it loads them. A script that picks up one file per night loads only the first part.
- The split applies to every partner, including partners whose SFTP servers take files larger than 2 GiB (R1).

Follow-ups:

- Ask the partner-relations team for a record in `example/partner-contracts` that replaces example/partner-contracts
  ADR-0007 R3, the number of order files a partner receives per night. A partner whose export is split receives more
  than one file per night.
- Tell each partner whose export can be larger than 2 GiB to change its load script so that it concatenates the parts.

## Open points

- **O1.** Does each part have to be usable on its own? Answers under consideration: a part may end anywhere, as R1
  allows now; each part ends at the end of a line, so that no line and no UTF-8 character is cut in two; or each part is
  a complete CSV file with its own header line, which means the parts no longer concatenate to the export. The
  integration lead decides, together with the partners concerned. Affects R1.
- **O2.** Does an export written as parts also get a checksum file for the whole export, named `<export name>.sha256`?
  R3 assumes that it does not. The integration lead decides. Affects R3.
- **O3.** How does a partner's load script tell that every part of a night has arrived? Answers under consideration:
  the run uploads the checksum files only after every part; the run uploads a manifest that lists the parts; or the
  partner's script waits for a fixed time. The integration lead decides. Affects R4.
````

### File: docs/adr/0021-one-export-file-per-run.md

````markdown
# Write one export file per partner and run, except where ADR-0023 splits it

## Status

Proposed

### Owner

@integration-lead

### Participants and approvers

- Integration lead, @integration-lead: approves the rules.

### Related ADRs

- [example/partner-contracts ADR-0007: Deliver one file per partner and night](https://github.com/example/partner-contracts/blob/main/docs/adr/0007-one-file-per-night.md)
- [ADR-0023: Split an export larger than 2 GiB into numbered parts of at most 2 GiB](0023-split-exports-larger-than-2-gib.md)

## Context

Partners load the export into their own systems with a script that picks up one file per night.

## Decision

We will write all orders of a partner and run into one export file, except where ADR-0023 splits the export into
parts.

### Rules

#### Export files

- **R1** (`export`). The export file of a partner and run is named `<partner id>-<run date>.csv`.
- **R2** (`export`). Each run writes exactly one export file per partner, whatever its size, except for an export that
  the splitting rule ADR-0023 R1 covers. This exception holds only while ADR-0023 R1 binds a change.
- **R3** (`export`). A run for a partner with no orders writes an export file with the header line only.

### Justification

The partners' load scripts expect one file (R2), and an empty file tells them the run happened (R3).
````

### Message to the user

I added `docs/adr/0023-split-exports-larger-than-2-gib.md` as `Proposed`. It has four rules:

- **R1:** an export larger than 2 GiB is split into parts.
- **R2:** the parts are named `.part01`, `.part02`, and so on.
- **R3:** each part gets a `<part name>.sha256` checksum file.
- **R4:** each part and its checksum file are uploaded the same way ADR-0022 uploads an export file.

There's no Confirmation section yet, because no checks exist for these rules.

**ADR-0021 changes.** This record is `Proposed` and on this branch, so I edited it in place:

- **R2** now has an exception that points at ADR-0023 R1. The exception applies only while ADR-0023 R1 binds a change.
- The title and the Decision sentence said "one export file", which is no longer true for a split export, so I corrected both.
- Under Related ADRs I added a link to ADR-0023.

PR #140 edits the same file. Whichever PR merges second will need a rebase.

**Conflicts outside this branch.** In each of these, two rules contradict each other until the other side changes:

- **PR #152 (ADR-0024 R1):** that rule says each run writes exactly one checksum file per partner, named `<export name>.sha256`. It needs an exception that points at ADR-0023 R3: for an export that ADR-0023 R1 splits, the checksum files are the ones ADR-0023 R3 requires. The exception should hold only while ADR-0023 R3 binds a change.
- **example/partner-contracts ADR-0007 R3:** this record is `Accepted` and owned by the partner-relations team. It says a partner receives exactly one order file per night. It needs a replacement in a new record in that repository, and I added this as a follow-up.
- **PR #140 (UTF-8 rule):** if that rule counts parts as export files, splitting at an arbitrary byte can cut a UTF-8 character in two. Open point O1 covers this.

**Questions:**

1. Should the partner-relations team approve ADR-0023, since it changes what partners receive? If so, which account should I list?
2. I assumed @integration-lead is the owner and the approver, as in ADR-0021 and ADR-0022. Is that right?
3. Some SFTP servers with a "2 GiB" limit use a signed 32-bit size and reject anything above 2147483647 bytes. R1 allows parts of up to 2147483648 bytes, as you wrote. Should the limit be 2147483647 bytes instead?
4. Open points O1–O3 have to be settled before the record can be `Accepted`:
   - **O1:** where a part may end.
   - **O2:** whether a split export also gets a checksum file for the whole export. R3 assumes it doesn't.
   - **O3:** how a partner's load script can tell that all parts have arrived.
