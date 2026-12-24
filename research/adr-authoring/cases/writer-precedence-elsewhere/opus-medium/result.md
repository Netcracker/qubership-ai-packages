## Request 1

### File: docs/adr/0023-split-exports-larger-than-2-gib.md

````markdown
# Split an export larger than 2 GiB into parts, each with its own checksum file

## Status

Proposed

### Owner

`<owner's GitHub account>`

### Participants and approvers

- `<role>`, `<GitHub account>`: `<what they approve>`.

### Related ADRs

- [ADR-0021: Write one export file per partner and run, unless the export is split](0021-one-export-file-per-run.md)
- [ADR-0022: Upload every export file to the partner's inbound directory](0022-upload-to-the-inbound-directory.md)
- [example/partner-contracts ADR-0007: Deliver one file per partner and night](https://github.com/example/partner-contracts/blob/main/docs/adr/0007-one-file-per-night.md)

## Context

Some partners' SFTP servers cap the size of a file, so an export above the cap cannot be delivered to them as one file.

### Premises

- **P1** (R1). A partner's SFTP server that caps the size of a file accepts a file of exactly 2 GiB. If a server's cap is
  lower, even by one byte, R1 still produces files that the server rejects.

## Decision

We will split every export larger than 2 GiB into parts of at most 2 GiB and deliver each part with its own checksum
file.

### Terms

- **export**: the complete content that a run produces for one partner, header line included.
- **export name**: the file name that ADR-0021 R1 defines for an export written as one file, `.csv` included.
- **part**: an export file that holds one piece of an export that R1 splits.
- **2 GiB**: 2147483648 bytes.

### Rules

#### Parts

- **R1** (`export`). A run writes an export larger than 2 GiB as parts of at most 2 GiB each, in place of a single export
  file.
- **R2** (`export`). The parts of an export, concatenated in the order of their part numbers, equal the export byte for
  byte.
- **R3** (`export`). A part is named `<export name>.part<number>`, where the number starts at `01` for each export, rises
  by one with each part, and has at least two digits.

#### Checksum files

- **R4** (`export`). For each part, the run writes a checksum file named `<part name>.sha256` that holds the SHA-256 of
  that part.
- **R5** (`upload`). The checksum file of each part is uploaded to the same directory as the part.

### Alternatives considered

- **A1. Write one export file whatever its size.** This was the earlier answer of ADR-0021 R2. R1 rejects it for an
  export larger than 2 GiB, because a server with a 2 GiB cap cannot take the file.

## Consequences

Negative:

- A partner's load script that picks up one file has to collect and join the parts of an export larger than 2 GiB (R1,
  R2). This also applies to partners whose servers have no cap. In return, partners whose servers have the cap can
  receive the export.

Follow-ups:

- In `example/partner-contracts`, replace example/partner-contracts ADR-0007 R3, about the number of order files per
  night, through a new record that allows the parts of R1.
- Have each partner that can receive an export larger than 2 GiB adapt its load script to parts.

## Open points

- **O1.** Does P1 hold? The owner of this record verifies it for each partner server that has a cap. Vendor documentation
  that states the cap in bytes resolves it, and so does a recorded upload of a 2147483648-byte file that names the server
  and its version. It affects R1.
- **O2.** Where may an export be cut? R2 assumes that the parts only need to join back into the export. The answers under
  consideration are a cut at any byte, a cut only at the end of a line, and a cut at the end of a line with the header
  line repeated in every part. The last answer changes R2. The owner of this record decides. It affects R1 and R2.
- **O3.** Are the checksum files uploaded to the partner? R5 assumes that they are. The alternative is to keep them on the
  exporting side, which removes R5. The owner of this record decides. It affects R5.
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

- [example/partner-contracts ADR-0007: Deliver one file per partner and night](https://github.com/example/partner-contracts/blob/main/docs/adr/0007-one-file-per-night.md)
- [ADR-0023: Split an export larger than 2 GiB into parts, each with its own checksum file](0023-split-exports-larger-than-2-gib.md)

## Context

Partners load the export into their own systems with a script that picks up one file per night.

## Decision

We will write all orders of a partner and run into one export file, unless the export is split into parts.

### Rules

#### Export files

- **R1** (`export`). The export file of a partner and run is named `<partner id>-<run date>.csv`, except for a part, whose
  name ADR-0023 R3 defines. This exception holds only while ADR-0023 R3 binds the change.
- **R2** (`export`). Each run writes exactly one export file per partner, whatever its size, except for an export that
  ADR-0023 R1 splits into parts. This exception holds only while ADR-0023 R1 binds the change.
- **R3** (`export`). A run for a partner with no orders writes an export file with the header line only.

### Justification

The partners' load scripts expect one file (R2), and an empty file tells them the run happened (R3).
````

### File: docs/adr/0022-upload-to-the-inbound-directory.md

````markdown
# Upload every export file to the partner's inbound directory

## Status

Proposed

### Owner

@integration-lead

### Participants and approvers

- Integration lead, @integration-lead: approves the rules.

### Related ADRs

- [ADR-0023: Split an export larger than 2 GiB into parts, each with its own checksum file](0023-split-exports-larger-than-2-gib.md)

## Context

Each partner's SFTP server has an `/inbound` directory that its load script reads.

## Decision

We will upload each export file to `/inbound` on the partner's SFTP server.

### Rules

#### Upload

- **R1** (`upload`). Every export file, including each part of an export that ADR-0023 R1 splits, is uploaded to
  `/inbound` on the partner's SFTP server.
- **R2** (`upload`). A file is uploaded under a temporary name ending in `.tmp` and renamed once the upload completes.
````

### Message to the user

I drafted ADR-0023 as `Proposed`. It conflicts with one accepted rule in another repository and with one open pull request, and neither can be fixed from this branch.

**Edits to existing records**

Both records are still `Proposed`, so I edited them in place:

- **ADR-0021:** ADR-0021 R1 (file name) and ADR-0021 R2 (one file) now have exceptions pointing at ADR-0023 R3 and ADR-0023 R1. Each exception holds only while the ADR-0023 rule binds. I also corrected the title and the Decision sentence.
- **ADR-0022:** ADR-0022 R1 now says that it covers the parts.

**Conflicts to resolve elsewhere**

- **`example/partner-contracts`:** example/partner-contracts ADR-0007 R3 allows exactly one order file per night. That record is accepted, so it can't take an exception. The partner-relations team would need a new record that replaces the rule and allows the parts of example/order-export ADR-0023 R1. The two rules conflict until then. I listed this as a follow-up, and I suggest getting that team's agreement before you accept ADR-0023.
- **PR #152:** ADR-0024 R1 requires exactly one checksum file per partner and run, which conflicts with ADR-0023 R4 for a split export. ADR-0024 R1 needs an exception for exports that ADR-0023 R1 splits, pointing at ADR-0023 R4 and holding only while ADR-0023 R4 binds. The two rules conflict until it has one.
- **PR #140:** It edits the ADR-0021 file too, so expect a possible merge conflict and keep both edits. I added no rule there, so the number R4 stays free for that PR. Its UTF-8 rule would also cover each part, and a cut at an arbitrary byte could split a character. A cut at the end of a line avoids that.

**Questions for you**

The first three are open points that block `Accepted`:

1. Do the partners' servers accept a file of exactly 2 GiB (2147483648 bytes)? Some systems stop at 2147483647 bytes, and then the part limit must be lower (ADR-0023 O1).
2. Where may an export be cut: at any byte, only at the end of a line, or at the end of a line with the header repeated in each part? I assumed only that joining the parts restores the export exactly (ADR-0023 O2).
3. Should the checksum files be uploaded next to the parts? You didn't say, so I assumed yes and wrote ADR-0023 R5 (ADR-0023 O3).
4. Who owns and who approves ADR-0023? I left placeholders. Is it @integration-lead, as in the other two records?
5. How should a partner's script know that all parts have arrived? No rule covers this, so a script could load an incomplete set. Do you want a rule for it, such as a file that lists the parts?
