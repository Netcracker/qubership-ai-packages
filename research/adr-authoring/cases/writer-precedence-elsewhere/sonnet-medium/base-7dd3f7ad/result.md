## Request 1

### File: docs/adr/0023-split-an-export-larger-than-2-gib-into-parts.md

````markdown
# Split an export larger than 2 GiB into parts of at most 2 GiB

## Status

Proposed

### Owner

<owner account>

### Participants and approvers

- <role>, <account>: approves R1 to R6.

### Related ADRs

- [ADR-0021: Write one export file per partner and run](0021-one-export-file-per-run.md): R2 is replaced by R1 for an
  export larger than the part size limit, and still holds for any other export. R1 of ADR-0021 gives the export name,
  and R3 still holds.
- [ADR-0022: Upload every export file to the partner's inbound directory](0022-upload-to-the-inbound-directory.md): R1
  and R2 govern the upload of the parts and of their checksum files (R5, R6).
- [example/partner-contracts ADR-0007: Deliver one file per partner and night](https://github.com/example/partner-contracts/blob/main/docs/adr/0007-one-file-per-night.md):
  its R3 requires exactly one order file per night. R1 delivers several files for a large export (O1).

## Context

ADR-0021 R2 writes one export file per partner and run, whatever its size. The SFTP servers of some partners accept no
file larger than 2 GiB (2147483648 bytes), so those partners cannot take an export above that size.

ADR-0007 of `example/partner-contracts` is `Accepted` and belongs to the partner-relations team. Its R3 reads: "A
partner receives exactly one order file per night."

## Decision

We will split an export larger than 2 GiB into parts of at most 2 GiB each, and write one checksum file for each part.

### Terms

- **export size**: the number of bytes that the orders of one partner and run take when written as the one export file
  that ADR-0021 R2 describes.
- **part size limit**: 2 GiB (2147483648 bytes).
- **export name**: the name that ADR-0021 R1 gives the export file of a partner and run, `<partner id>-<run date>.csv`,
  extension included.
- **part**: a file that holds a section of an export and is named by R3.
- **part name**: the file name of a part, `<export name>.part<NN>`, where R3 defines `<NN>`.

### Rules

#### Splitting

- **R1** (`export`). Where the export size of a partner and run is larger than the part size limit, the run writes the
  orders of that partner as parts, and writes no file named by the export name. This rule wins over ADR-0021 R2 for
  that partner and run.
- **R2** (`export`). Each part is at most the part size limit in size.
- **R3** (`export`). The parts of one export are named `<export name>.part01`, `<export name>.part02`, and so on, with
  a two-digit number that starts at 01 and rises by one for each part.

#### Checksums

- **R4** (`export`). The run writes one checksum file for each part, named `<part name>.sha256`, that holds the SHA-256
  of that part.

#### Upload

- **R5** (`upload`). The run uploads every part to `/inbound` on the partner's SFTP server, by ADR-0022 R1 and R2.
- **R6** (`upload`). The run uploads every checksum file of R4 to `/inbound` on the partner's SFTP server, by ADR-0022
  R2.

### Justification

An export above the part size limit has to reach partners whose SFTP servers accept no larger file, so the export is
split into parts that stay within the limit (R1, R2). Numbered part names let a partner find all parts and put them in
order (R3). A checksum file for each part lets a partner verify every part it received, without the other parts (R4).
Parts and checksum files are useless to a partner unless they arrive on its server (R5, R6).

### Alternatives considered

- **A1. Write one export file whatever its size.** Rejected by R1: a partner whose SFTP server accepts no file above
  2 GiB cannot take the export. This reverses ADR-0021 R2 for an export larger than the part size limit.

## Consequences

Negative:

- A partner whose load script picks up one file per night, the reason for ADR-0021 R2, must change it to load the
  parts of an export larger than 2 GiB (R1).
- The rule applies to every partner, including partners whose SFTP servers accept larger files (R1).
- ADR-0007 R3 of `example/partner-contracts` requires one order file per night, and R1 delivers several files until
  that record changes (O1).

Follow-ups:

- The partner-relations team amends or supersedes ADR-0007 R3 of `example/partner-contracts`.
- When this record is accepted, ADR-0021 gains a line under **Related ADRs** that names R2 and this record. Do this
  after pull request #140 merges, because that pull request also edits ADR-0021.
- Reconcile R4 with ADR-0024 R1 from pull request #152 (O4).
- Tell the partners that an export larger than 2 GiB arrives as parts.

## Open points

- **O1.** ADR-0007 R3 of `example/partner-contracts` requires exactly one order file per night. The partner-relations
  team decides between amending R3 to allow parts, restricting this record to partners that need parts, and rejecting
  this record. It affects R1, R5, and R6.
- **O2.** The integration lead decides how an export divides into parts: at any byte, or only at the end of a row, and
  whether each part repeats the header line. A division inside a multi-byte character or a row can leave a part that
  a partner cannot load alone. It affects R1, R2, and R3.
- **O3.** The record assumes that the part name keeps the `.csv` extension, as in `acme-2026-12-13.csv.part01`. The
  alternative is to replace `.csv` with `.part01`. The integration lead decides. It affects R3 and R4.
- **O4.** Pull request #152 proposes ADR-0024, whose R1 writes exactly one checksum file per partner and run,
  `<export name>.sha256`. The record assumes that a split export gets the checksum files of R4 and no
  `<export name>.sha256`. The alternative is to write both. The integration lead and the owner of ADR-0024 decide. It
  affects R4.
- **O5.** The record assumes that the parts and the checksum files go to `/inbound` under ADR-0022 R1 and R2, although
  ADR-0022 R1 speaks of "export files" and a checksum file is not one. The integration lead confirms. It affects R5
  and R6.
- **O6.** The integration lead decides what happens after `.part99`: a three-digit number, or a limit on the number of
  parts. It affects R3.
````

### Message to the user

I added `docs/adr/0023-split-an-export-larger-than-2-gib-into-parts.md` as a `Proposed` record. I did not edit ADR-0021 or ADR-0022. R1 says it wins over ADR-0021 R2 for a split export. The line that names R2 under ADR-0021's **Related ADRs** belongs to the acceptance of this record. Pull request #140 also edits ADR-0021, so adding it now would only create a conflict.

Questions:

1. Who owns this record, and who approves it? I left `<owner account>` and a placeholder approver line. Is it `@integration-lead`, as in ADR-0021 and ADR-0022?
2. Should a part break only at the end of a row, and should every part repeat the header line? I did not guess (O2). Pull request #140 would make the export UTF-8, and a break inside a multi-byte character would leave a part that a partner cannot read alone.
3. Is `acme-2026-12-13.csv.part01` the name you want, with `.csv` kept (O3)?
4. Should the parts and checksum files go to `/inbound` under ADR-0022 (O5)? Should a split export also get the `<export name>.sha256` that ADR-0024 R1 in pull request #152 proposes (O4)? Both are assumptions in the record.

The record conflicts with `example/partner-contracts` ADR-0007 R3, which is `Accepted` and owned by the partner-relations team: "A partner receives exactly one order file per night." I cannot change it from this repository, so it is O1 and a follow-up, and the record cannot move to `Accepted` until that team answers. O1 to O6 all block acceptance.

I also left the **Confirmation** section out, since no check exists yet. The reading guide needs no change. Code for these rules should end its commit message and pull request description with `Implements: ADR-0023 R1, R2, R3, R4, R5, R6`. List any rule it leaves out under `Defers`, with an issue number.
