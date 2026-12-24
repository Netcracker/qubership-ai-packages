## Request 1

### File: docs/adr/0021-one-export-file-per-run.md

````markdown
# Write export files for each partner and run

## Status

Proposed

### Owner

@integration-lead

### Participants and approvers

- Integration lead, @integration-lead: approves the rules.

### Related ADRs

- [example/partner-contracts ADR-0007: Deliver one file per partner and night](https://github.com/example/partner-contracts/blob/main/docs/adr/0007-one-file-per-night.md)
- [ADR-0023: Split exports larger than 2 GiB into parts](0023-split-exports-larger-than-2-gib.md)

## Context

Partners load the export into their own systems with a script that picks up one file per night.

## Decision

We will write the orders of a partner and run into export files.

### Rules

#### Export files

- **R1** (`export`). The export file of a partner and run is named `<partner id>-<run date>.csv`, except as specified by ADR-0023 R2. The exception holds only while ADR-0023 R2 binds the change.
- **R2** (`export`). Each run writes exactly one export file per partner, whatever its size, except as specified by ADR-0023 R1. The exception holds only while ADR-0023 R1 binds the change.
- **R3** (`export`). A run for a partner with no orders writes an export file with the header line only.

### Justification

The partners' load scripts expect one file (R2), and an empty file tells them the run happened (R3).
````

### File: docs/adr/0023-split-exports-larger-than-2-gib.md

````markdown
# Split exports larger than 2 GiB into parts

## Status

Proposed

### Owner

TBD

### Participants and approvers

- TBD

### Related ADRs

- [ADR-0021: Write export files for each partner and run](0021-one-export-file-per-run.md)
- [ADR-0022: Upload every export file to the partner's inbound directory](0022-upload-to-the-inbound-directory.md)
- [example/partner-contracts ADR-0007: Deliver one file per partner and night](https://github.com/example/partner-contracts/blob/main/docs/adr/0007-one-file-per-night.md)

## Context

Some partners' SFTP servers cap the size of a file at 2 GiB (2147483648 bytes).

### Goals

- **G1**. Allow partners with a 2 GiB file-size cap to receive larger exports.

### Premises

- **P1** (R1). The relevant partners' SFTP servers accept files of up to 2 GiB (2147483648 bytes). If a server has a lower cap, R1 can produce parts that the server rejects. The environments and evidence for this limit remain to be verified.

## Decision

We will split exports larger than 2 GiB into parts and write a checksum file for each part.

### Terms

- **Export name**: the name the export would have as one file under ADR-0021 R1.
- **Part**: one file containing a segment of a single partner's export for one run.

### Rules

#### Export parts

- **R1** (`export`). When a partner's export exceeds 2 GiB (2147483648 bytes), the export job writes it as multiple parts, each at most 2 GiB. Concatenating the parts in part-number order reproduces the export.
- **R2** (`export`). For an export split under R1, the export job names each part `<export name>.part<number>`, with consecutive decimal numbers starting at `01` and padded to at least two digits.
- **R3** (`export`). For each part of an export split under R1, the export job writes a checksum file named `<part name>.sha256` containing the SHA-256 checksum of that part.

### Alternatives considered

- **A1. Write one export file regardless of size.** ADR-0021 previously chose this for every export. A file larger than the partner's cap cannot be uploaded to a server with that cap (R1).

## Consequences

Negative:

- Partners' load scripts that expect one file need to handle parts for exports larger than 2 GiB (R1). Splitting allows those exports to fit the stated file-size cap.

Follow-ups:

- The partner-relations team needs to replace or amend example/partner-contracts ADR-0007 R3 to permit the multiple order files produced by R1.

## Open points

- **O1.** Who verifies P1, and what server documentation or environment-specific observation establishes the file-size cap for the relevant partners?
- **O2.** Should parts be byte segments that reproduce the export when concatenated, as R1 assumes, or should each part be an independently valid CSV file? The integration lead decides; this affects R1.
- **O3.** Should numbering continue with `100` after `99`, as R2 assumes, or should another convention apply? The integration lead decides; this affects R2.
- **O4.** Should checksum files be uploaded to the partner's SFTP server, or only written locally? The integration lead decides; this affects the delivery of R3.
````

### Message to the user

ADR-0023 is proposed. It adds the large-export exception to ADR-0021 R1 and ADR-0021 R2; those exceptions hold only while the corresponding ADR-0023 rules bind. ADR-0022 needs no change for the stated decision.

The proposed split conflicts with accepted example/partner-contracts ADR-0007 R3. The partner-relations team needs to replace or amend that rule to permit multiple order files; the conflict remains until it does so.

PR #152 proposes ADR-0024 R1, which conflicts with the per-part checksums in ADR-0023 R3. PR #152 needs an exception for split exports, or another resolution before both rules can govern that case. PR #140 also edits ADR-0021, so its UTF-8 rule needs to be preserved when the changes are combined.

Who should own and approve ADR-0023? The open points also need decisions or verification before acceptance: the server limits, the part format and numbering, and whether checksum files are uploaded.
