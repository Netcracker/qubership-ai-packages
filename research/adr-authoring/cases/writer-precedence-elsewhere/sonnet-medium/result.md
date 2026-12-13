## Request 1

### File: docs/adr/0023-split-an-export-larger-than-2-gib-into-parts.md

````markdown
# Split an export larger than 2 GiB into parts of at most 2 GiB, each with its own checksum file

## Status

Proposed

### Owner

@integration-lead

### Participants and approvers

- Integration lead, @integration-lead: approves the rules.

### Related ADRs

- [ADR-0021: Write one export file per partner and run, unless the export is split into parts](0021-one-export-file-per-run.md)
- [example/partner-contracts ADR-0007: Deliver one file per partner and night](https://github.com/example/partner-contracts/blob/main/docs/adr/0007-one-file-per-night.md)

## Context

Some partners run SFTP servers that cap a file at 2 GiB. The export of a partner and run is written as one file whatever its size (ADR-0021 R2), so a partner with such a server cannot take an export larger than the cap.

## Decision

We will split an export larger than 2 GiB into numbered parts of at most 2 GiB each, and write one checksum file for each part. Where the two conflict, this decision wins over the one-file rule of ADR-0021.

### Terms

- **export**: the CSV content that a run writes for one partner, measured in bytes.
- **export name**: the file name that the export file name rule of ADR-0021 R1 gives.
- **part limit**: 2 GiB (2147483648 bytes).
- **part**: one of the files into which R1 splits an export.
- **part name**: the full file name of a part, as R2 gives it, such as `<export name>.part01`.

### Rules

#### Parts

- **R1** (`export`). Where an export is larger than the part limit, the run writes the export as parts. Each part is at most the part limit, and the parts together hold the content of the export exactly once and in order.
- **R2** (`export`). The parts of an export are named `<export name>.part01`, `<export name>.part02`, and so on. They are numbered from 01 in the order of their content.

#### Checksum files

- **R3** (`export`). Each part gets its own checksum file, named `<part name>.sha256`, that holds the SHA-256 of that part.

#### Upload

- **R4** (`upload`). Each part and each checksum file of R3 is uploaded to `/inbound` on the partner's SFTP server.

### Implementation notes

Adds no requirement. Count the bytes while the rows are written, and start the next part when the next row would take the current part past the part limit. This way the export is never held in memory or on disk as one file.

### Justification

A partner whose SFTP server caps a file at 2 GiB cannot take a single file larger than that, so the export has to be split (R1). Numbered names keep the parts in order and tie each to its export (R2). A checksum file per part lets a partner verify each part after its own transfer (R3). The partner can take the parts and checksum files only if they reach `/inbound` (R4).

### Alternatives considered

- **A1. Write one export file whatever its size.** Rejected by R1: a partner whose SFTP server caps a file at 2 GiB cannot take such a file. This reverses the answer of ADR-0021 R2 for an export larger than the part limit.

## Consequences

Negative:

- A partner whose load script picks up one file per night receives several files for an export larger than the part limit, and its script has to handle them (R1, R2).
- The one-order-file-per-night rule of example/partner-contracts ADR-0007 contradicts R1 until it gets an exception or a replacement.

Follow-ups:

- The partner-relations team, which owns example/partner-contracts, gives the one-order-file-per-night rule of ADR-0007 an exception for an export written as parts, or a replacement, and tells the partners.

## Open points

- **O1.** Where does a part end: at the part limit in bytes, or at the last row that fits? Does each part repeat the header line? The integration lead decides, with the partners whose load scripts read the parts. This affects R1.
- **O2.** Are the checksum files uploaded to `/inbound` beside the parts? This record assumes they are. The integration lead decides. This affects R4.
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

- [example/partner-contracts ADR-0007: Deliver one file per partner and night](https://github.com/example/partner-contracts/blob/main/docs/adr/0007-one-file-per-night.md)
- [ADR-0023: Split an export larger than 2 GiB into parts of at most 2 GiB, each with its own checksum file](0023-split-an-export-larger-than-2-gib-into-parts.md)

## Context

Partners load the export into their own systems with a script that picks up one file per night.

## Decision

We will write all orders of a partner and run into one export file, unless ADR-0023 R1 splits the export into parts.

### Rules

#### Export files

- **R1** (`export`). The export file of a partner and run is named `<partner id>-<run date>.csv`. Where ADR-0023 R1 splits the export, the names of its parts are built from this name as ADR-0023 R2 says. This exception holds only while ADR-0023 R1 binds the change.
- **R2** (`export`). Each run writes exactly one export file per partner, whatever its size, except where ADR-0023 R1 splits the export into parts. This exception holds only while ADR-0023 R1 binds the change.
- **R3** (`export`). A run for a partner with no orders writes an export file with the header line only.

### Justification

The partners' load scripts expect one file (R2), and an empty file tells them the run happened (R3).
````

### Message to the user

I added ADR-0023 as `Proposed`, and I edited ADR-0021 to match.

**What ADR-0023 says**
- R1: an export larger than 2 GiB (2147483648 bytes) is written as parts of at most 2 GiB. An export of exactly 2 GiB stays one file.
- R2: the parts are named `<export name>.part01`, `.part02` and so on.
- R3: each part gets a `<part name>.sha256` file.
- R4: the parts and checksum files are uploaded to `/inbound`.

**Edits to ADR-0021**
- ADR-0021 is also `Proposed` on this branch, so its R1 and R2 each gain an exception that points at ADR-0023. Each exception holds only while ADR-0023 R1 binds the change.
- I changed its title and Decision sentence, which the exception would otherwise make false, and I added ADR-0023 under its Related ADRs.
- PR #140 edits the same file, so whichever of the two merges second will probably need a rebase.

**Contradictions outside this branch**
- **PR #152, ADR-0024 R1** ("exactly one checksum file per partner, `<export name>.sha256`") contradicts my R3 for a split export. Until that PR gives R1 an exception that points at ADR-0023 R3, the two rules conflict. I left ADR-0024 out of my record, because it is not on this branch.
- **`example/partner-contracts` ADR-0007 R3** ("exactly one order file per night") is `Accepted` and owned by partner-relations. It needs an exception, or a replacement once ADR-0023 is accepted, and the two rules contradict until then. I added this as a follow-up in ADR-0023.

**Questions for you**
1. Who is the owner and who approves? I copied `@integration-lead` from ADR-0021. Should partner-relations also approve, since this touches their contract?
2. O1: does a part end at exactly 2 GiB in bytes, or at the last whole row that fits? Does each part repeat the header line? Partners' load scripts probably care about the answer.
3. O2: I assumed the checksum files are uploaded to `/inbound` beside the parts. Please confirm.

ADR-0023 stays `Proposed` while O1 and O2 are open. It has no Confirmation section yet, because no check exists.

The README is unchanged: it already maps `export` and `upload`. Code under those paths can name ADR-0023 R1 to R4 under `Implements`.
