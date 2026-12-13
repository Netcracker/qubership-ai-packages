## Request 1

### File: docs/adr/0023-split-an-export-larger-than-2-gib-into-parts.md

````markdown
# Split an export larger than 2 GiB into parts of at most 2 GiB

## Status

Proposed

### Owner

@integration-lead

### Participants and approvers

- Integration lead, @integration-lead: approves the rules.

### Related ADRs

- [ADR-0021: Write one export file per partner and run](0021-one-export-file-per-run.md)
- [ADR-0022: Upload every export file to the partner's inbound directory](0022-upload-to-the-inbound-directory.md)
- [example/partner-contracts ADR-0007: Deliver one file per partner and night](https://github.com/example/partner-contracts/blob/main/docs/adr/0007-one-file-per-night.md)

## Context

The SFTP servers of some partners cap a file at 2 GiB (2147483648 bytes) and cannot take a larger export file. The
one-file rule of ADR-0021 R2 writes an export as one file whatever its size.

## Decision

We will split an export larger than 2 GiB into parts of at most 2 GiB each, and write a checksum file for each part.

### Terms

- **export**: all orders of a partner and run, as the bytes of the file that the run would write if it did not split.
- **export name**: the file name that the naming rule of ADR-0021 R1 gives to the export file of a partner and run.
- **part size limit**: 2 GiB, which is 2147483648 bytes.
- **part**: a file that R1 writes as one piece of an export.
- **part name**: the file name of a part, as R2 states it.

### Rules

#### Parts

- **R1** (`export`). Where an export is larger than the part size limit, the run writes it as parts in place of one
  export file. Each part is at most the part size limit, and the parts joined in ascending part number give the export
  byte for byte.
- **R2** (`export`). The parts of an export are named `<export name>.part01`, `<export name>.part02`, and so on, in the
  order of their bytes in the export.

#### Checksums

- **R3** (`export`). Each part has a checksum file named `<part name>.sha256` that holds the SHA-256 of that part.

#### Upload

- **R4** (`upload`). Each part and each checksum file of a part is uploaded to `/inbound` on the partner's SFTP server.

### Justification

A partner whose SFTP server caps a file at the part size limit can take each part (R1). The numbered names tell the
partner in which order to join the parts (R2). A checksum file per part lets the partner verify each part on its own
(R3). The parts and their checksum files go to the directory that the partner's load script already reads (R4).

## Consequences

Negative:

- A partner receives several files for an export larger than the part size limit, so the load script that picks up one
  file per night has to join the parts (R1).
- The one-file rule of ADR-0021 R2 gives way for such an export. ADR-0021 R2 states the exception.

Follow-ups:

- Ask the partner-relations team to give the one-order-file-per-night rule of example/partner-contracts ADR-0007 R3 an
  exception, or a replacement, for an export that R1 splits.

## Open points

- **O1.** Directory of the parts and checksum files. R4 assumes `/inbound`, the directory of ADR-0022 R1, and ADR-0022
  R2 then applies to these files too. The integration lead decides whether another directory is wanted. Affects R4.
- **O2.** Place of a cut between two parts. R1 allows a cut at any byte, so a part can end inside a CSV row or inside a
  UTF-8 sequence. The other answer is a cut at the last line end within the part size limit, so that each part holds
  whole rows. The integration lead decides, with the partners that load a part on its own. Affects R1.
````

### File: docs/adr/0021-one-export-file-per-run.md

````markdown
# Write one export file per partner and run, except an export that ADR-0023 splits

## Status

Proposed

### Owner

@integration-lead

### Participants and approvers

- Integration lead, @integration-lead: approves the rules.

### Related ADRs

- [example/partner-contracts ADR-0007: Deliver one file per partner and night](https://github.com/example/partner-contracts/blob/main/docs/adr/0007-one-file-per-night.md)
- [ADR-0023: Split an export larger than 2 GiB into parts of at most 2 GiB](0023-split-an-export-larger-than-2-gib-into-parts.md)

## Context

Partners load the export into their own systems with a script that picks up one file per night.

## Decision

We will write all orders of a partner and run into one export file, except an export that is split into parts under
ADR-0023 R1.

### Rules

#### Export files

- **R1** (`export`). The export file of a partner and run is named `<partner id>-<run date>.csv`.
- **R2** (`export`). Each run writes exactly one export file per partner, whatever its size, except where ADR-0023 R1
  writes the export as parts. This exception holds only while ADR-0023 R1 binds the change.
- **R3** (`export`). A run for a partner with no orders writes an export file with the header line only.

### Justification

The partners' load scripts expect one file (R2), and an empty file tells them the run happened (R3).
````

### Message to the user

I added ADR-0023 as `Proposed` with four rules. R1 and R2 cover the split and the part names, R3 covers the checksum file per part, and R4 covers the upload. I also edited ADR-0021 in place, because it is `Proposed` on this branch:
- **R2:** it now has an exception for an export that ADR-0023 R1 splits. The exception says it holds only while ADR-0023 R1 binds the change.
- **Title and Decision sentence:** both are corrected, because the exception made them false.
- **Related ADRs:** it gains a link to ADR-0023.

Rules that conflict with the new record, and what each needs:
- **`example/partner-contracts` ADR-0007 R3** ("exactly one order file per night") is `Accepted` in another repository. It contradicts ADR-0023 R1 until the partner-relations team gives it an exception or a replacement for split exports. I put this under Follow-ups in ADR-0023.
- **ADR-0024 R1 (PR #152)** requires exactly one checksum file per partner, `<export name>.sha256`. That contradicts ADR-0023 R3 for a split export, and this branch doesn't contain ADR-0024. PR #152 needs an exception that points at ADR-0023 R3, or the two rules will contradict each other.
- **PR #140** also edits ADR-0021, where it adds R4 (UTF-8). My edits to the title, the Decision sentence, R2 and Related ADRs may produce a textual merge conflict with it. Whichever merges second needs a rebase.

Open points I wrote, both for the integration lead:
- **O1:** I assumed the parts and checksum files go to `/inbound`. ADR-0022 R2 (temporary `.tmp` name, then rename) then applies to them too.
- **O2:** you didn't say where a cut falls. R1 allows a cut at any byte, which can split a CSV row or a UTF-8 character. The alternative is to cut at the last line end within 2 GiB. This matters for partners that load each part on its own.

I wrote no rule for the case of more than 99 parts, because it needs an export of about 200 GiB. Say so if you want one.

Questions:
1. I used `@integration-lead` as owner and approver because ADR-0021 and ADR-0022 do. Is that right? Should a partner-relations account approve too, given the conflict with ADR-0007 R3?
2. Code under `src/export` and `src/upload` that implements these rules should end its commit message and PR description with `Implements: ADR-0023 R1, R2, R3, R4`. Any rule it leaves out goes under `Defers`, with an issue or PR number.
