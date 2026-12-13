## Request 1

### File: docs/adr/0023-split-exports-larger-than-2-gib-into-parts.md

````markdown
# Split an export larger than 2 GiB into parts of at most 2 GiB

## Status

Proposed

### Owner

<owner account>

### Participants and approvers

- <role>, <account>: approves the rules.

### Related ADRs

- [ADR-0021: Write one export file per partner and run](0021-one-export-file-per-run.md)
- [example/partner-contracts ADR-0007: Deliver one file per partner and night](https://github.com/example/partner-contracts/blob/main/docs/adr/0007-one-file-per-night.md)

## Context

The SFTP servers of some partners cap a file at 2 GiB (2147483648 bytes). The export of a partner and run can be larger,
and the run writes it as one file, so those partners cannot take it.

## Decision

We will split an export larger than 2 GiB into parts of at most 2 GiB each, and write one checksum file for each part.

### Terms

- **export**: all orders of a partner and run, as the rows of the export file that ADR-0021 describes.
- **export name**: the file name of the export file of a partner and run, as the naming rule of ADR-0021 R1 sets it.
- **export size**: the number of bytes the export would have if the run wrote it as one file.
- **part size limit**: 2 GiB (2147483648 bytes).

### Rules

#### Parts

- **R1** (`export`). Where the export size of a partner and run is larger than the part size limit, the run writes the
  export as parts and writes no file named `<export name>`.
- **R2** (`export`). Each part is at most the part size limit in bytes. No row of the export is divided between two
  parts, and the parts, read in the order of their numbers, hold every row of the export once, in the order of the
  export.
- **R3** (`export`). A part is named `<export name>.part<NN>`, where `<NN>` is the position of the part in the export,
  written with two digits and counted from `01`.

#### Checksum files

- **R4** (`export`). The run writes for each part a checksum file named `<part name>.sha256`, which holds the SHA-256 of
  that part alone.

### Justification

A partner whose SFTP server caps a file at 2 GiB can take the export only if no file is larger than that (R1, R2). A
number in each name tells the partner the order of the parts (R3). The parts reach the partner as separate files, so the
partner checks each one on its own, as soon as it arrives (R4).

The one-file rule of ADR-0021 R2 gives way for this case. A cap on the partner's server cannot be changed by the export,
and the reason for the rule, a load script that picks up one file, matters less than an export the server refuses.

### Alternatives considered

- **A1. Write one checksum file for all parts.** Rejected by R4: the partner could not check a part before the last
  part arrives.
- **A2. Write one file and ask each affected partner to raise the cap of its server.** The export does not control the
  partner's server, so the export would stay undeliverable until the partner acts.

## Consequences

Negative:

- A partner's load script that picks up one file per night has to handle `<export name>.part<NN>` files for an export
  larger than the part size limit (R1).
- The one-file-per-night rule of example/partner-contracts ADR-0007 contradicts R1 for such an export, until that
  repository gets a replacement for it.

Follow-ups:

- The partner-relations team writes a record in example/partner-contracts that replaces the one-file-per-night rule of
  ADR-0007 for an export that this record splits, and accepts it together with this record.
- Once this record is accepted, ADR-0021 gains a line under **Related ADRs** that names this record and the rule it
  limits.

## Open points

- **O1.** Does each part repeat the header line of the export, or only the first part carry it? R2 assumes that only
  `.part01` carries it, so that the parts read in order give the export. The integration lead decides, with the
  partners' load scripts in view. It affects R2.
- **O2.** Are the parts and their checksum files uploaded to `/inbound` under the upload rules of ADR-0022? The answer
  under consideration is that both are, and that ADR-0022 then names parts and checksum files, or that a part counts as
  an export file there. The integration lead decides. It affects R3, R4, and the upload rules of ADR-0022.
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
- [ADR-0023: Split an export larger than 2 GiB into parts of at most 2 GiB](0023-split-exports-larger-than-2-gib-into-parts.md)

## Context

Partners load the export into their own systems with a script that picks up one file per night.

## Decision

We will write all orders of a partner and run into one export file, except where ADR-0023 splits the export into parts.

### Rules

#### Export files

- **R1** (`export`). The export file of a partner and run is named `<partner id>-<run date>.csv`.
- **R2** (`export`). Each run writes exactly one export file per partner, except for an export that ADR-0023 R1 splits
  into parts. This exception holds only while ADR-0023 R1 binds the change.
- **R3** (`export`). A run for a partner with no orders writes an export file with the header line only.

### Justification

The partners' load scripts expect one file (R2), and an empty file tells them the run happened (R3).
````

### Message to the user

I added ADR-0023 as `Proposed`, with four rules in the `export` layer. R1 is the split above 2 GiB. R2 sets the part size and says rows are not divided. R3 is the `.part01` naming. R4 is the `<part name>.sha256` file per part.

Since ADR-0021 is `Proposed` on this branch, I edited it directly instead of treating it as superseded. R2 now has an exception that points at ADR-0023 R1. The exception holds only while ADR-0023 R1 binds the change. I also changed the title, the Decision sentence and **Related ADRs** of ADR-0021, because "one file" was no longer true for large exports. ADR-0023 names nothing of ADR-0021 as replaced.

Questions for you:

1. Who is the owner and who approves? I left `<owner account>` and a placeholder approver line in ADR-0023.
2. Does each part repeat the header line? I assumed not, so that the parts read in order give the export (O1).
3. Are the parts and checksum files uploaded to `/inbound`? ADR-0022 R1 says "every export file", so it is unclear whether it covers them (O2). I did not touch ADR-0022.
4. Do you want a checksum of the whole export too? Your request gives only per-part checksums, and R4 says nothing more.

Conflicts that this change cannot fix:

- **PR #152, ADR-0024 R1:** it requires exactly one `<export name>.sha256` per partner. That contradicts ADR-0023 R4 for a split export. ADR-0024 R1 needs an exception that points at ADR-0023 R4, and the exception should hold only while ADR-0023 R4 binds the change. Until it has one, the two rules contradict each other. I did not cite ADR-0024 in the record, because this branch does not contain it.
- **example/partner-contracts ADR-0007 R3:** it requires exactly one order file per night, and it is `Accepted`. That repository needs a new record that replaces R3 for an export that ADR-0023 splits. Both records should be accepted together, because R3 binds until then. I listed this under Follow-ups. The partner-relations team owns it.
- **PR #140:** it edits ADR-0021 too, adding R4. My edits touch the title, the Decision sentence, **Related ADRs** and R2, so expect a textual conflict in one of the two pull requests.

When ADR-0023 is accepted, ADR-0021 needs the line under **Related ADRs** that I listed under Follow-ups. Code under `src/export` that brings these rules should end its commit message and pull request description with `Implements: ADR-0023 R1, R2, R3, R4`.
