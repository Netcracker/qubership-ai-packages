## Request 1

### File: docs/adr/0023-split-exports-over-2-gib.md

````markdown
# Split an export larger than 2 GiB into parts, each with its own checksum file

## Status

Proposed

### Owner

@integration-lead

### Participants and approvers

- Integration lead, @integration-lead: approves the rules.

### Related ADRs

- [ADR-0021: Write one export file per partner and run, split above 2 GiB](0021-one-export-file-per-run.md)
- [ADR-0022: Upload every export file to the partner's inbound directory](0022-upload-to-the-inbound-directory.md)
- [example/partner-contracts ADR-0007: Deliver one file per partner and night](https://github.com/example/partner-contracts/blob/main/docs/adr/0007-one-file-per-night.md)

## Context

Some partners' SFTP servers cap a file at 2 GiB, so they cannot take a larger export as one file.

### Premises

- **P1** (R1). A partner's SFTP server that caps file size accepts a file of 2147483648 bytes (2 GiB). The source is the
  request for this decision, which names no server or version (O1). If a server's cap is lower, the upload of a
  full-size part fails.

## Decision

We will split an export larger than 2 GiB into parts of at most 2 GiB each, and write a checksum file for each part.

### Terms

- **export**: the CSV data of one partner and run, header line included, whether it is written as one file or as parts.
- **export name**: the file name that ADR-0021 R1 gives the export file of a partner and run, `.csv` included (O3).
- **part**: one of the files that R1 has a run write for an export.

### Rules

#### Parts

- **R1** (`export`). A run writes an export larger than 2147483648 bytes (2 GiB) as two or more parts, each at most
  2147483648 bytes, in place of one export file.
- **R2** (`export`). The parts of an export are named `<export name>.part01`, `<export name>.part02`, and so on.
- **R3** (`export`). Joining the parts of an export byte for byte, in the order of their numbers, yields the export.

#### Checksum files

- **R4** (`export`). For each part, a run writes a checksum file, `<part name>.sha256`, holding the SHA-256 of that
  part.
- **R5** (`upload`). The checksum file of each part is uploaded to `/inbound` on the partner's SFTP server.

### Alternatives considered

- **A1. Write one export file whatever its size.** This was the earlier answer of ADR-0021. A partner whose SFTP server
  caps a file at 2 GiB cannot take a larger export that way. Rejected by R1.

## Consequences

Negative:

- A partner that receives a split export has to join the parts before loading it (R3). A load script that picks up one
  file per night needs a change, also where the partner's SFTP server has no cap (R1).

Follow-ups:

- `example/partner-contracts`, owned by the partner-relations team: replace example/partner-contracts ADR-0007 R3 so
  that a partner can receive an export larger than 2 GiB as several files.
- Partner load scripts: join the parts of a split export before loading it.

## Open points

- **O1.** Does every capped partner server accept a file of 2147483648 bytes, or is a cap one byte or more lower? The
  integration lead verifies P1 with the server's documentation or a recorded upload that names the server version. A
  lower cap changes the limit in R1.
- **O2.** Where may a part end? The integration lead decides. The answers are: at any byte, as R3 allows; only at the end
  of a line, with R3 unchanged; or at the end of a line with the header line in every part, so that each part loads on
  its own. The last answer changes R3. The question affects R1 and R3.
- **O3.** Does the export name include `.csv`, as in `<partner id>-<run date>.csv.part01`, or not, as in
  `<partner id>-<run date>.part01`? The integration lead decides. The answer affects R2 and R4.
- **O4.** Do partners need the checksum files on their SFTP server? R5 assumes that they do. The integration lead
  decides.
````

### File: docs/adr/0021-one-export-file-per-run.md

````markdown
# Write one export file per partner and run, split above 2 GiB

## Status

Proposed

### Owner

@integration-lead

### Participants and approvers

- Integration lead, @integration-lead: approves the rules.

### Related ADRs

- [example/partner-contracts ADR-0007: Deliver one file per partner and night](https://github.com/example/partner-contracts/blob/main/docs/adr/0007-one-file-per-night.md)
- [ADR-0023: Split an export larger than 2 GiB into parts, each with its own checksum file](0023-split-exports-over-2-gib.md)

## Context

Partners load the export into their own systems with a script that picks up one file per night.

## Decision

We will write all orders of a partner and run into one export file, except where an export is large enough to be split
into parts.

### Rules

#### Export files

- **R1** (`export`). The export file of a partner and run is named `<partner id>-<run date>.csv`, except that the parts
  of a split export are named as ADR-0023 R2 states. This exception, not the rest of this rule, holds only while
  ADR-0023 R2 binds the change.
- **R2** (`export`). Each run writes exactly one export file per partner, whatever its size, except that an export is
  split into parts as ADR-0023 R1 states. This exception, not the rest of this rule, holds only while ADR-0023 R1 binds
  the change.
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

- [ADR-0023: Split an export larger than 2 GiB into parts, each with its own checksum file](0023-split-exports-over-2-gib.md)

## Context

Each partner's SFTP server has an `/inbound` directory that its load script reads.

## Decision

We will upload each export file to `/inbound` on the partner's SFTP server.

### Rules

#### Upload

- **R1** (`upload`). Every export file, including each part of an export split under ADR-0023 R1, is uploaded to
  `/inbound` on the partner's SFTP server.
- **R2** (`upload`). A file is uploaded under a temporary name ending in `.tmp` and renamed once the upload completes.
````

### Message to the user

I added ADR-0023 as `Proposed`. Because ADR-0021 is also still `Proposed`, I edited it in place:

- ADR-0021 R1 and ADR-0021 R2 now carry exceptions for split exports, and its title and Decision sentence match.
- I clarified ADR-0022 R1 so that parts are uploaded too.

**Conflicts outside this branch**

- **example/partner-contracts ADR-0007 R3** is `Accepted` and allows exactly one order file per night. Splitting an export breaks that rule, and your override of ADR-0021 doesn't change it. The partner-relations team needs to replace it, and the two rules conflict until then. I listed this as a follow-up.
- **PR #152, ADR-0024 R1** allows exactly one checksum file per partner and run. It needs an exception such as: "except that a split export has one checksum file per part, as ADR-0023 R4 states; this exception, not the rest of this rule, holds only while ADR-0023 R4 binds the change." This wording assumes you don't also want a checksum of the whole export. The two rules conflict until the exception is added.
- **PR #140** edits ADR-0021 too, so expect a possible merge conflict. Its ADR-0021 R4 (UTF-8) also matters for ADR-0023 O2: a cut at any byte can split a character, leaving a part that isn't valid UTF-8 on its own. If parts must be valid UTF-8, don't allow cuts at any byte.

**Questions for you** (ADR-0023 can't be `Accepted` until these are settled)

1. **Cap (ADR-0023 O1):** do the partner servers really accept 2147483648 bytes? Some limits are one byte lower, at 2147483647. Which server documentation or test upload can confirm it?
2. **Cut points (ADR-0023 O2):** can a part end anywhere, only at a line end, or must each part be a loadable CSV with its own header? I assumed only that joining the parts gives back the export.
3. **Names (ADR-0023 O3):** is it `….csv.part01` or `….part01`? I assumed `.csv` stays.
4. **Checksum upload (ADR-0023 O4):** should the `.sha256` files go to `/inbound` with the parts? I assumed yes. If the load scripts read everything in that directory, they need to skip these files.

I also took `.sha256` to mean that each checksum file holds the SHA-256 of its part.
