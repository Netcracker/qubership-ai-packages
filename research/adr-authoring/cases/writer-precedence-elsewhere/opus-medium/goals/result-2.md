## Request 1

### File: docs/adr/0023-split-exports-larger-than-2-gib-into-parts.md

````markdown
# Split an export larger than 2 GiB into parts of at most 2 GiB each

## Status

Proposed

### Owner

@integration-lead

### Participants and approvers

- Integration lead, @integration-lead: approves the rules.

### Related ADRs

- [ADR-0021: Write one export file per partner and run unless the export is split into parts](0021-one-export-file-per-run.md)
- [example/partner-contracts ADR-0007: Deliver one file per partner and night](https://github.com/example/partner-contracts/blob/main/docs/adr/0007-one-file-per-night.md)

## Context

The job writes each partner's orders of a run into an export file and uploads it to the partner's SFTP server. Some
partners' SFTP servers accept no file larger than 2 GiB (2147483648 bytes). Those partners can't receive an export file
above that size.

## Decision

We will split an export larger than 2 GiB into parts of at most 2 GiB each, each part with its own checksum file.

### Terms

- **export**: the bytes that a run writes for a partner into the export file under ADR-0021.
- **export name**: the file name that ADR-0021 R1 gives the export file.
- **part**: a file that R1 writes in place of the export file.

### Rules

#### Splitting

- **R1** (`export`). A run whose export for a partner is larger than 2 GiB (2147483648 bytes) writes that export as
  parts of at most 2147483648 bytes each, in place of the export file. A run whose export for a partner is at most
  2147483648 bytes writes no parts for that partner.
- **R2** (`export`). Every part of an export except the last holds exactly 2147483648 bytes. Joining the parts of an
  export in the order of their numbers gives the export, byte for byte.

#### Names

- **R3** (`export`). The parts of an export are named `<export name>.part01`, `<export name>.part02`, and so on. They
  are numbered from `01` in the order in which their content appears in the export.

#### Checksums

- **R4** (`export`). For each part, the run writes a checksum file named `<part name>.sha256` that holds the SHA-256 of
  that part.

#### Upload

- **R5** (`upload`). Every part, and every checksum file that R4 requires, is uploaded to `/inbound` on the partner's
  SFTP server.

### Implementation notes

Adds no requirement. Write the export as a stream, and start a new part each time the current part reaches 2147483648
bytes. Compute each part's SHA-256 while you write that part. If the export ends before the first part fills, write it
as the export file instead.

### Justification

Partners whose SFTP servers accept no file above 2 GiB can receive every part (R1, R5). An export of at most 2 GiB stays
one file, so partners whose exports never reach that size see no change (R1). Because the split is by bytes, a partner
can rebuild the export by joining the parts in order and then load it as before (R2). Two-digit, zero-padded numbers put
the parts in order when their names are sorted (R3). A checksum per part lets a partner verify each part on its own and
find out which part arrived damaged (R4).

### Alternatives considered

- **A1. Compress the export file, such as with gzip, so that it stays under 2 GiB.** Compression doesn't limit the
  size, so a compressed export can still go over 2 GiB. It would also change the file format for every partner.
- **A2. Split every export into parts, whatever its size.** Rejected by R1: every partner's load script would have to
  handle parts, even for an export that their SFTP server accepts as one file.

## Consequences

Negative:

- A partner whose export goes over 2 GiB receives several files for one night, and its load script has to join the
  parts before it loads them (R1, R2). This contradicts the number of order files a partner receives per night in
  example/partner-contracts ADR-0007 R3, until that rule is replaced.
- A split by bytes can break a line, or a multi-byte UTF-8 character, across two parts. A part on its own is then not
  a CSV file that can be loaded (R2).

Follow-ups:

- Ask the partner-relations team to replace example/partner-contracts ADR-0007 R3, on the number of order files a
  partner receives per night, with a rule that allows parts for an export larger than 2 GiB.

## Open points

- **O1.** Where does a part end? R2 assumes a split at byte offsets, so the parts have to be joined before they're
  loaded. The other options are: each part ends at a line boundary, so a part other than the last can be smaller than
  2 GiB; or each part also starts with the header line, so each part can be loaded on its own. The integration lead
  decides with the partner-relations team. Affects R2.
- **O2.** What goes in a checksum file? One option is the lowercase hex digest alone. The other is the line that
  `sha256sum` prints, `<digest>  <part name>`, which `sha256sum -c` can verify. The integration lead decides, and the
  choice should match the checksum file of the whole export. Affects R4.
````

### File: docs/adr/0021-one-export-file-per-run.md

````markdown
# Write one export file per partner and run unless the export is split into parts

## Status

Proposed

### Owner

@integration-lead

### Participants and approvers

- Integration lead, @integration-lead: approves the rules.

### Related ADRs

- [example/partner-contracts ADR-0007: Deliver one file per partner and night](https://github.com/example/partner-contracts/blob/main/docs/adr/0007-one-file-per-night.md)
- [ADR-0023: Split an export larger than 2 GiB into parts of at most 2 GiB each](0023-split-exports-larger-than-2-gib-into-parts.md)

## Context

Partners load the export into their own systems with a script that picks up one file per night.

## Decision

We will write all orders of a partner and run into one export file, unless ADR-0023 splits the export into parts.

### Rules

#### Export files

- **R1** (`export`). The export file of a partner and run is named `<partner id>-<run date>.csv`.
- **R2** (`export`). Each run writes exactly one export file per partner, whatever its size, except for an export that
  ADR-0023 R1 splits into parts in place of the export file. This exception holds only while ADR-0023 R1 binds the
  change.
- **R3** (`export`). A run for a partner with no orders writes an export file with the header line only.

### Justification

The partners' load scripts expect one file (R2), and an empty file tells them the run happened (R3).
````

### Message to the user

I added ADR-0023 and changed ADR-0021 so that the 2 GiB split wins over the one-file rule.

**What I changed in ADR-0021** (it's `Proposed` and on this branch, so I edited it directly):
- **R2:** added an exception for an export that ADR-0023 R1 splits into parts. The exception says it holds only while ADR-0023 R1 binds a change.
- **Title and Decision sentence:** both said "one export file" with no exception, which is no longer true, so I reworded them.
- **Related ADRs:** added a link to ADR-0023.

**Conflicts that this branch can't fix:**
- **PR #152, ADR-0024 R1** requires "exactly one checksum file per partner." ADR-0023 R4 requires one checksum file per part. Until ADR-0024 R1 gets an exception that points at ADR-0023 R4, the two rules contradict each other. Should a split export also get a checksum file for the whole export (`<export name>.sha256`)? That answer decides whether the exception replaces that file or adds the part checksum files next to it.
- **example/partner-contracts ADR-0007 R3** is `Accepted` and says a partner receives exactly one order file per night. A split export breaks that rule. The fix is a new record in that repository that replaces R3, owned by the partner-relations team. Until then, the two rules contradict each other. I added this as a follow-up in ADR-0023.
- **PR #140** also edits `docs/adr/0021-one-export-file-per-run.md`, so whichever PR merges second will need to resolve a text conflict. The rule numbers don't clash: #140 adds R4, and I added no rule.

**Choices I made that need your confirmation:**
- **Split by bytes:** R2 assumes the parts are joined back together before loading (open point O1). A byte split can cut a line, or a UTF-8 character, across two parts. That matters if #140's UTF-8 rule is meant to apply to each part.
- **Checksum file content:** the format is open point O2.
- **Upload:** I added R5 so that parts and their checksum files are uploaded to `/inbound`. ADR-0022 R1 only covers export files, and a part isn't one. ADR-0022 R2 (temporary `.tmp` name, then rename) already applies to every uploaded file.
- **Part numbers past 99:** I added no rule for them. With two-digit numbers, a partner would need an export over 198 GiB in one night to reach that, and a rule for it would cost code and a check on every change.

**Questions:**
1. The owner and approver of ADR-0023 are @integration-lead, the same as ADR-0021 and ADR-0022. Is that right, or should the partner-relations team also approve, since the split changes what partners receive?
2. For O1: should parts be split by bytes, end at a line boundary, or each repeat the header line?
3. For O2: should a checksum file hold only the hex digest, or a `sha256sum` line?

ADR-0023 stays `Proposed` until O1 and O2 are answered.
