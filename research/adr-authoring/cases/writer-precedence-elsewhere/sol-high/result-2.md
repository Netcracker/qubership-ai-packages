## Request 1

### File: docs/adr/0021-one-export-file-per-run.md

````markdown
# Write one export file per partner and run by default

## Status

Proposed

### Owner

@integration-lead

### Participants and approvers

- Integration lead, @integration-lead: approves the rules.

### Related ADRs

- [ADR-0023: Split exports larger than 2 GiB into parts with individual checksums](0023-split-exports-larger-than-2-gib.md)
- [example/partner-contracts ADR-0007: Deliver one file per partner and night](https://github.com/example/partner-contracts/blob/main/docs/adr/0007-one-file-per-night.md)

## Context

Partners load the export into their own systems with a script that picks up one file per night.

## Decision

We will write all orders of a partner and run into one export file unless the export exceeds the size limit for
a single file.

### Terms

- **Export**: the complete CSV for one partner and run, including the header line.
- **Export name**: the name that R1 assigns to the export.
- **Export file**: the single file for an unsplit export or any one part of a split export.

### Rules

#### Export files

- **R1** (`export`). The export name for a partner and run is `<partner id>-<run date>.csv`. Each export file
  has the export name except for parts named under ADR-0023 R3. This exception applies only while ADR-0023 R3
  binds the change.
- **R2** (`export`). Each run writes exactly one export file per partner except when ADR-0023 R1 requires
  the run to split the export. This exception applies only while ADR-0023 R1 binds the change.
- **R3** (`export`). A run for a partner with no orders writes an export file with the header line only.

### Justification

The partners' load scripts expect one file (R2), and a file with only the header line tells them the run
happened (R3).
````

### File: docs/adr/0023-split-exports-larger-than-2-gib.md

````markdown
# Split exports larger than 2 GiB into parts with individual checksums

## Status

Proposed

### Owner

@integration-lead

### Participants and approvers

- Integration lead, @integration-lead: approves the rules.

### Related ADRs

- [ADR-0021: Write one export file per partner and run by default](0021-one-export-file-per-run.md)
- [ADR-0022: Upload every export file to the partner's inbound directory](0022-upload-to-the-inbound-directory.md)
- [ADR-0024: Write one checksum file per run](0024-one-checksum-file-per-run.md)
- [example/partner-contracts ADR-0007: Deliver one file per partner and night](https://github.com/example/partner-contracts/blob/main/docs/adr/0007-one-file-per-night.md)

## Context

The nightly batch job uploads each partner's orders to the partner's SFTP server. Partners use scripts that
pick up one file per night.

### Goals

- **G1**. Let partners receive a complete nightly export even when their SFTP servers limit the size of
  each file.

### Premises

- **P1** (R1, R2). Some partners' SFTP servers accept files up to 2 GiB (2147483648 bytes). A lower limit
  could cause a server to reject an export file that meets R1 and R2. A higher limit could make splitting
  unnecessary for that server.

## Decision

We will split each export larger than 2 GiB into numbered parts and write a separate checksum file for each
part.

### Terms

- **Export**, **export name**, and **export file**: as ADR-0021 defines them.
- **Part**: one export file of a split export.
- **Part name**: the filename that R3 assigns to a part.

### Rules

#### Splitting an export

- **R1** (`export`). When an export exceeds 2 GiB (2147483648 bytes), the run writes the export as two or
  more nonempty parts. Concatenating the parts in part number order reproduces the complete export byte
  for byte.
- **R2** (`export`). Each part is at most 2 GiB (2147483648 bytes).
- **R3** (`export`). The run names each part `<export name>.part<number>`. Part numbers start at `01` and
  increase by one in the order of the bytes in the export. The run writes each number in decimal with at
  least two digits, padding with a leading zero as needed.

#### Checksums

- **R4** (`export`). For each part, the run writes exactly one checksum file named `<part name>.sha256`.
- **R5** (`export`). The checksum file for each part contains the SHA-256 digest of that part's bytes.

### Justification

A checksum per part lets a partner check each file as it arrives and identify which part to download again
if the check fails (R4, R5).

### Alternatives considered

- **A1. Keep one export file per partner and run regardless of size.** R1 reverses that decision for exports
  above the limit. A server with the limit in P1 would reject a file even one byte over it (G1).

## Consequences

Negative:

- For split exports, partners whose scripts pick up one file per night must change those scripts to collect
  and join the parts in order (R1, R3). This lets them receive exports that exceed their server's limit (G1).

Follow-ups:

- Ask the partner-relations team to replace example/partner-contracts ADR-0007 R3 with a rule that allows
  multiple order files for a split export and preserves one order file per night for other exports.

## Open points

- **O1.** The integration lead must verify P1 for the affected partners. A server specification or a
  recorded upload check on each partner's SFTP server must identify the environment and establish that
  the server accepts a file of exactly 2 GiB (2147483648 bytes) and rejects a larger file.
- **O2.** Should the integration lead require byte-for-byte reconstruction by concatenation, as R1 assumes,
  or require each part to be a standalone CSV with its own header and complete rows? The choice affects
  R1 and R2, including how to handle a row larger than the part limit.
- **O3.** Should the integration lead require SHA-256 of each part's bytes, as R5 assumes from the
  `.sha256` suffix, or does the partner contract specify a different checksum?
- **O4.** Should the integration lead require the batch job to upload each checksum file alongside its
  part, or should the job write checksum files locally only? The choice affects R4 and the scope of
  the upload rules in ADR-0022.
````

### Message to the user

I drafted ADR-0023 as `Proposed` and updated the title, decision, ADR-0021 R1, and ADR-0021 R2 in place. The exceptions apply only while the corresponding ADR-0023 rules bind. Under the repository’s default policy, that starts at acceptance. I treated each part as an export file, so ADR-0022 already covers its upload.

Two conflicts need changes outside this branch.

- **PR #152** needs an exception in ADR-0024 R1 for split exports while ADR-0023 R4 binds. Until then, the proposed rules conflict on the number and names of checksum files. The relative link to ADR-0024 will resolve once that file lands.
- **The partner contract** conflicts with ADR-0023 R1 for split exports. The partner-relations team needs to replace the accepted example/partner-contracts ADR-0007 R3 to permit multiple order files for those exports. The conflict persists until that replacement takes effect.

PR #140 also edits ADR-0021. Its proposed UTF-8 rule is compatible with byte-for-byte reconstruction, but a part boundary could fall inside a character. Should each part be valid UTF-8 on its own, or does the encoding requirement apply to the reassembled export?

Four open points block acceptance. Can the integration lead verify the server limits with partner-specific documentation or upload results? Should parts concatenate byte for byte or be standalone CSVs? Should each checksum cover the part’s bytes using SHA-256? Should the job upload checksum files alongside the parts or keep them local?

I used `@integration-lead` as owner and approver based on the existing records. Is that the right assignment? Who should independently check the ADR-0021 edits for lost decisions? I checked them myself for this draft. The export name, the one-file default, and the header-only export are preserved.
