## Request 1

### File: docs/adr/0023-split-exports-larger-than-2-gib.md

````markdown
# Split an export larger than 2 GiB into parts with a checksum file each

## Status

Proposed

### Owner

@integration-lead

### Participants and approvers

- Integration lead, @integration-lead: approves the rules.

### Related ADRs

- [ADR-0021: Write one export file per partner and run, and split one larger than 2 GiB](./0021-one-export-file-per-run.md)
- [example/partner-contracts ADR-0007: Deliver one file per partner and night](https://github.com/example/partner-contracts/blob/main/docs/adr/0007-one-file-per-night.md)

## Context

Some partners' SFTP servers cap the size of a file at 2 GiB, so they cannot take a larger export as one file. Partners
load the export into their own systems with a script that picks up one file per night.

### Premises

- **P1** (R1). A partner's SFTP server that caps the file size accepts a file of 2 GiB (2147483648 bytes). No
  specification, vendor documentation, or recorded observation confirms this yet. If a server's limit is lower, such as
  2147483647 bytes, it rejects a part of the size that R1 allows.

## Decision

We will split an export larger than 2 GiB into parts of at most 2 GiB each, and write a checksum file for each part.

### Terms

- **export**: the CSV data of one partner and run, header line included.
- **export name**: the file name that ADR-0021 R1 gives the export of a partner and run, `.csv` included.
- **split export**: an export larger than 2 GiB (2147483648 bytes).
- **part**: one of the export files that hold a split export.

### Rules

#### Parts

- **R1** (`export`). A run writes each split export as two or more parts of at most 2 GiB (2147483648 bytes) each,
  instead of one file.
- **R2** (`export`). A part of a split export is named `<export name>.part<NN>`, where `<NN>` is a two-digit number that
  starts at `01` and increases by 1 in the order of the data.
- **R3** (`export`). Concatenating the parts of a split export in the order of their numbers gives the export byte for
  byte.

#### Checksum files

- **R4** (`export`). For each part of a split export, the run writes one checksum file, `<part name>.sha256`, holding the
  SHA-256 of that part.
- **R5** (`upload`). Every checksum file of a part is uploaded to `/inbound` on the partner's SFTP server.

### Alternatives considered

- **A1. Write one export file whatever its size.** This is the earlier answer that this record reverses for a split
  export. A partner's SFTP server that caps a file at 2 GiB cannot take that file. Rejected by R1.

## Consequences

Negative:

- A partner's load script that picks up one file per night has to be changed to collect and join the parts of a split
  export (R1, R3).
- A split export is split for every partner, including a partner whose SFTP server accepts larger files (R1).

Follow-ups:

- Ask the partner-relations team to replace example/partner-contracts ADR-0007 R3 with a rule that allows the parts of a
  split export.

## Open points

- **O1.** Does every capped partner server accept a file of 2147483648 bytes (P1)? @integration-lead verifies it with a
  recorded upload of a file of that size to such a server, naming the server software and version. A lower limit changes
  the size in R1 and in the term **split export**.
- **O2.** Does `<export name>` include `.csv`? This record assumes that it does, as in
  `<partner id>-<run date>.csv.part01`. The other answer is `<partner id>-<run date>.part01`. @integration-lead decides.
  Affects R2 and R4.
- **O3.** Where is a split export cut? This record assumes a cut at any byte, so that the partner joins the parts before
  loading them. The other answer is a cut between rows, with each part a CSV file that loads on its own, which also
  needs a decision about the header line. @integration-lead decides. Affects R3.
- **O4.** Are the checksum files of the parts uploaded with them? This record assumes that they are. The other answer is
  that they stay with the job. @integration-lead decides. Affects R5.
````

### File: docs/adr/0021-one-export-file-per-run.md

````markdown
# Write one export file per partner and run, and split one larger than 2 GiB

## Status

Proposed

### Owner

@integration-lead

### Participants and approvers

- Integration lead, @integration-lead: approves the rules.

### Related ADRs

- [example/partner-contracts ADR-0007: Deliver one file per partner and night](https://github.com/example/partner-contracts/blob/main/docs/adr/0007-one-file-per-night.md)
- [ADR-0023: Split an export larger than 2 GiB into parts with a checksum file each](./0023-split-exports-larger-than-2-gib.md)

## Context

Partners load the export into their own systems with a script that picks up one file per night.

## Decision

We will write all orders of a partner and run into one export file, and split an export larger than 2 GiB into parts.

### Rules

#### Export files

- **R1** (`export`). The export file of a partner and run is named `<partner id>-<run date>.csv`. While ADR-0023 R2
  binds the change, the parts of an export larger than 2 GiB are named as ADR-0023 R2 requires instead.
- **R2** (`export`). Each run writes exactly one export file per partner, whatever its size. While ADR-0023 R1 binds the
  change, an export larger than 2 GiB is written as ADR-0023 R1 requires instead.
- **R3** (`export`). A run for a partner with no orders writes an export file with the header line only.

### Justification

The partners' load scripts expect one file (R2), and an empty file tells them the run happened (R3).
````

### Message to the user

I added ADR-0023 as `Proposed` and edited ADR-0021: its title, its Decision sentence, its Related ADRs, and exceptions in ADR-0021 R1 and ADR-0021 R2. The R1 exception is needed because the part names differ from the `.csv` name. ADR-0022 is unchanged; since a part counts as an export file, its upload rules cover the parts.

**Partner impact:** ADR-0021 says partners' load scripts pick up one file per night. Those scripts need to handle parts before a partner receives a split export.

**Conflicts outside this branch**

- **Pull request #152:** ADR-0024 R1 requires exactly one checksum file per partner, which contradicts ADR-0023 R4 for a split export. It needs an exception such as: "While ADR-0023 R4 binds the change, a run with an export larger than 2 GiB writes the checksum files that ADR-0023 R4 requires instead."
- **`example/partner-contracts`:** example/partner-contracts ADR-0007 R3 requires exactly one order file per night. That record is `Accepted`, so the partner-relations team has to replace the rule in a new record. The two rules contradict each other until then. I listed this as a follow-up.
- **Pull request #140:** it edits ADR-0021 too, so expect a merge conflict. Its UTF-8 rule also matters for O3: a cut at any byte can split a multibyte character, leaving a part that is not valid UTF-8 by itself. If that rule applies to each part, either cut between characters or rows, or give that rule an exception.

**Questions to settle before acceptance**

1. Do the capped servers accept exactly 2147483648 bytes? Some limits are one byte lower (2147483647). Can you record a test upload, with the server software and version?
2. Should the names be `….csv.part01` (my assumption) or `….part01`?
3. Should the split be at any byte, with the partner joining the parts (my assumption), or between rows, with each part loadable on its own?
4. Should the checksum files be uploaded to `/inbound` too? I assumed so (ADR-0023 R5).

I also assumed that @integration-lead owns and approves ADR-0023, as for the other two records. Tell me if it should be someone else.
