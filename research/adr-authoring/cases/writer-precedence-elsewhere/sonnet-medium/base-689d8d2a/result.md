## Request 1

### File: docs/adr/0023-split-large-exports-into-parts.md

````markdown
# Split an export larger than 2 GiB into parts of at most 2 GiB

## Status

Proposed

### Owner

@integration-lead

### Participants and approvers

- Integration lead, @integration-lead: approves the rules.

### Related ADRs

- [ADR-0021: Write one export file per partner and run, except for an export written as parts](0021-one-export-file-per-run.md)
- [example/partner-contracts ADR-0007: Deliver one file per partner and night](https://github.com/example/partner-contracts/blob/main/docs/adr/0007-one-file-per-night.md)

## Context

The SFTP servers of some partners cap a file at 2 GiB (2147483648 bytes). Such a server cannot take an export file
larger than that. ADR-0021 writes each export as one file whatever its size.

## Decision

We will split an export larger than 2 GiB (2147483648 bytes) into parts of at most that size, and write a checksum file
for each part.

### Terms

- **export**: the CSV content of all orders of one partner and run, as ADR-0021 writes it into an export file.
- **export name**: the file name that ADR-0021 R1 gives to the export file of a partner and run.
- **part size limit**: 2 GiB, which is 2147483648 bytes. Sizes in this record are sizes in bytes.
- **part**: a file that holds a contiguous section of an export and is named as R4 states.
- **part number**: the `<nn>` in the name of a part (R4).
- **part name**: the name of a part, as R4 states it.
- **checksum file**: a file that R5 requires.

### Rules

#### Splitting

- **R1** (`export`). When the export of a partner and run is larger than the part size limit, the run writes the export
  as parts and writes no export file for it.
- **R2** (`export`). Each part is at most the part size limit.
- **R3** (`export`). The parts of an export, taken in ascending part number and concatenated, are the export byte for
  byte.
- **R4** (`export`). A part is named `<export name>.part<nn>`, where `<nn>` is the part number. The part numbers of an
  export start at `01`, rise by one, and have at least two digits.

#### Checksums

- **R5** (`export`). Each part has a checksum file named `<part name>.sha256` that holds the SHA-256 of that part.

#### Upload

- **R6** (`upload`). Each part and each checksum file is uploaded to `/inbound` on the partner's SFTP server.

### Implementation notes

Adds no requirement. Write the export through a writer that starts the next part when the current one reaches the part
size limit, and update one SHA-256 digest per part as its bytes are written. The export then never has to exist as one
file.

### Justification

A server that caps a file at 2 GiB can take every part (R1, R2). The part names give the order in which a partner
joins the parts (R3, R4), and the checksum file of a part lets the partner verify that part right after the transfer,
without joining them first (R5). The parts and checksum files must reach the server to be of use to the partner (R6).

### Alternatives considered

- **A1. Write one export file per run whatever its size.** Rejected by R1: this is the answer of ADR-0021, and a file
  above 2 GiB cannot reach a partner whose server caps the file size. This record reverses that answer for an export
  larger than the part size limit.

## Consequences

Negative:

- On a night when an export is larger than the part size limit, a partner's load script sees several part files and
  their checksum files where it saw one file. This holds for every partner, also for one whose server has no cap (R1).
- The rule of example/partner-contracts ADR-0007 R3 that a partner receives exactly one order file per night
  contradicts R1 for such a night until that repository gains an exception or a replacement.

Follow-ups:

- The partner-relations team adds to example/partner-contracts an accepted record that replaces ADR-0007 R3 with a
  rule that allows the parts of R1 on a night when the export is larger than the part size limit.

## Open points

- **O1.** Must a part end at a line boundary and start with the header line? R3 assumes that parts are plain byte
  sections, so a line can span two parts and only the first part has the header line. A partner who loads each part
  alone needs the other answer. The integration lead decides. It affects R2, R3, and R5.
- **O2.** Does the checksum file go to `/inbound` beside its part? R6 assumes it does. A partner's load script that
  reads every file in `/inbound` may reject a `.sha256` file. The integration lead decides, with the partners. It
  affects R6.
````

### File: docs/adr/0021-one-export-file-per-run.md

````markdown
# Write one export file per partner and run, except for an export written as parts

## Status

Proposed

### Owner

@integration-lead

### Participants and approvers

- Integration lead, @integration-lead: approves the rules.

### Related ADRs

- [example/partner-contracts ADR-0007: Deliver one file per partner and night](https://github.com/example/partner-contracts/blob/main/docs/adr/0007-one-file-per-night.md)
- [ADR-0023: Split an export larger than 2 GiB into parts of at most 2 GiB](0023-split-large-exports-into-parts.md)

## Context

Partners load the export into their own systems with a script that picks up one file per night.

## Decision

We will write all orders of a partner and run into one export file, except for an export that ADR-0023 R1 writes as
parts.

### Rules

#### Export files

- **R1** (`export`). The export file of a partner and run is named `<partner id>-<run date>.csv`.
- **R2** (`export`). Each run writes exactly one export file per partner, except for an export that ADR-0023 R1 writes
  as parts. This exception holds only while ADR-0023 R1 binds the change.
- **R3** (`export`). A run for a partner with no orders writes an export file with the header line only.

### Justification

The partners' load scripts expect one file (R2), and an empty file tells them the run happened (R3).
````

### Message to the user

I added `docs/adr/0023-split-large-exports-into-parts.md` as `Proposed`. It has six rules: split above 2 GiB (R1, R2), concatenation and part names (R3, R4), a checksum file per part (R5), and upload (R6). I also edited ADR-0021, which is `Proposed` on this branch, so that ADR-0023 wins over its R2:

- **R2:** it now has an exception that points at ADR-0023 R1 and holds only while R1 binds the change.
- **Title and Decision sentence:** I changed both, because "one file whatever its size" no longer holds.
- **Related ADRs:** I added a line that links ADR-0023.
- **Merge with #140:** it adds R4 after R3. My edits are in other hunks, so I expect no textual conflict. Its UTF-8 rule is untouched, and the part files should carry it too.

I changed no code and no `README.md`, so the change owes no trailers.

Other records conflict with the new rules, and I could not fix them from this branch:

- **ADR-0024 R1 (PR #152):** "exactly one checksum file per partner, `<export name>.sha256`" contradicts ADR-0023 R5 for a split export. It needs an exception such as "except for an export that ADR-0023 R1 writes as parts, whose checksum files ADR-0023 R5 states". The exception should say it holds only while ADR-0023 R1 binds the change. Until it lands, the two rules contradict each other. I left #152 out of the record, because the record does not track delivery.
- **example/partner-contracts ADR-0007 R3:** it is `Accepted` and says a partner receives exactly one order file per night. It contradicts ADR-0023 R1 for a split export, and it keeps binding until the partner-relations team replaces it in an accepted record. I added this as a follow-up in ADR-0023. Please raise it with them.

Questions:

1. Is `@integration-lead` the right owner and approver? I copied it from ADR-0021 and ADR-0022.
2. O1: must each part end at a line boundary and repeat the header line? I assumed plain byte sections, so concatenating the parts gives the export. A partner that loads each part alone needs the other answer.
3. O2: should the `.sha256` files go to `/inbound` beside their parts? I assumed yes. A load script that reads everything in `/inbound` may reject them.
4. Should the split apply to every partner, or only to partners with a 2 GiB cap? I wrote it for every partner, as the request reads, and listed that as a negative consequence.
5. Part numbers use at least two digits, so the hundredth part is `.part100`. Say so if you want a different limit.
