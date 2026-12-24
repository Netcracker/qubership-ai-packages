## Request 1

### File: docs/adr/0023-split-large-exports-into-parts.md

````markdown
# Split an export larger than 2 GiB into parts, each with its own checksum file

## Status

Proposed

### Owner

@integration-lead

### Participants and approvers

- Integration lead, @integration-lead: approves the rules.

### Related ADRs

- [ADR-0021: Write one export file per partner and run unless the export is split](0021-one-export-file-per-run.md)
- [example/partner-contracts ADR-0007: Deliver one file per partner and night](https://github.com/example/partner-contracts/blob/main/docs/adr/0007-one-file-per-night.md)

## Context

The job uploads each partner's export to the partner's SFTP server, and partners load it with a script that picks up one
file per night. An export can be too large for a partner's server to accept as one file.

### Premises

- **P1** (R1). Partners' SFTP servers accept a file of up to 2 GiB (2147483648 bytes). No server documentation or
  recorded upload confirms this limit (O1). If a server's limit is lower, R1 produces files that the server rejects.

## Decision

We will split an export larger than 2 GiB into parts of at most 2 GiB each and give each part its own checksum file.

### Terms

- **export**: the CSV content that holds the orders of one partner and run.
- **export name**: the file name that ADR-0021 R1 gives the export file of a partner and run, including `.csv`.
- **part**: an export file that holds one piece of a split export.

### Rules

#### Parts

- **R1** (`export`). An export larger than 2 GiB (2147483648 bytes) is written as parts of at most 2 GiB (2147483648
  bytes) each.
- **R2** (`export`). The parts of an export are named `<export name>.part01`, `<export name>.part02`, and so on, numbered
  in the order of their content.

#### Checksum files

- **R3** (`export`). Each part has its own checksum file, `<part name>.sha256`, which holds the SHA-256 of that part.

### Justification

Partners whose SFTP servers cap a file at 2 GiB can take an export of any size in parts (R1).

### Alternatives considered

- **A1. Write one export file whatever its size.** This is the earlier answer that this record reverses for large
  exports. A partner whose server caps a file at 2 GiB cannot take a larger file. Rejected by R1.

## Consequences

Negative:

- A partner's load script that picks up one file per night needs a change to load a split export (R1).
- The part names do not give the number of parts, so a partner cannot tell from them whether every part has arrived (R2).
- A partner whose server has no 2 GiB limit also receives a large export in parts (R1).

Follow-ups:

- The partner-relations team needs to replace example/partner-contracts ADR-0007 R3 with a rule that allows a split
  export. Until then, that rule contradicts R1.
- Partners that can receive a split export need to adapt their load scripts.

## Open points

- **O1.** Does P1 hold, and is each partner's limit 2147483648 bytes or one byte less (2147483647 bytes)? The integration
  lead verifies it with the server vendor's documentation or a recorded upload to the server. Affects R1.
- **O2.** Where is an export cut, and which parts carry the CSV header line? The options are a cut between rows with a
  header in every part, a cut between rows with a header in the first part only, or a cut at any byte. The integration
  lead decides. Affects R1.
- **O3.** Does `<export name>` include `.csv`? This record assumes that it does, as in
  `<partner id>-<run date>.csv.part01`. The other option is `<partner id>-<run date>.part01`. The integration lead
  decides. Affects R2 and R3.
````

### File: docs/adr/0021-one-export-file-per-run.md

````markdown
# Write one export file per partner and run unless the export is split

## Status

Proposed

### Owner

@integration-lead

### Participants and approvers

- Integration lead, @integration-lead: approves the rules.

### Related ADRs

- [ADR-0023: Split an export larger than 2 GiB into parts, each with its own checksum file](0023-split-large-exports-into-parts.md)
- [example/partner-contracts ADR-0007: Deliver one file per partner and night](https://github.com/example/partner-contracts/blob/main/docs/adr/0007-one-file-per-night.md)

## Context

Partners load the export into their own systems with a script that picks up one file per night.

## Decision

We will write all orders of a partner and run into one export file, except where ADR-0023 splits the export.

### Rules

#### Export files

- **R1** (`export`). The export file of a partner and run is named `<partner id>-<run date>.csv`, except that, while
  ADR-0023 R2 binds a change, a part is named as ADR-0023 R2 requires.
- **R2** (`export`). Each run writes exactly one export file per partner, whatever its size, except that, while
  ADR-0023 R1 binds a change, an export that ADR-0023 R1 splits is written as its parts.
- **R3** (`export`). A run for a partner with no orders writes an export file with the header line only.

### Justification

The partners' load scripts expect one file (R2), and an empty file tells them the run happened (R3).
````

### Message to the user

I added ADR-0023 as `Proposed`. I also edited ADR-0021, which is still `Proposed`, so that the two don't contradict each other:

- ADR-0021 R1 and ADR-0021 R2 now have exceptions for split exports. The exceptions apply only while the matching ADR-0023 rule binds.
- I corrected the title and Decision sentence of ADR-0021 to match.

**Conflicts I couldn't fix from this branch**

- **example/partner-contracts ADR-0007 R3** says a partner receives exactly one order file per night. It is `Accepted`, so the partner-relations team needs to replace it with a rule that allows parts. Until then, it contradicts ADR-0023 R1. Please raise this with them before partners get split exports.
- **PR #152, ADR-0024 R1** requires exactly one checksum file per partner, which contradicts ADR-0023 R3. It needs an exception such as: "except that, while ADR-0023 R3 binds a change, an export that ADR-0023 R1 splits gets the checksum files of ADR-0023 R3 instead." Its title may need the same correction.
- **PR #140** edits ADR-0021 too, so expect a possible merge conflict. Its UTF-8 rule also matters for O2: a cut at any byte can split a character and leave a part that isn't valid UTF-8.

**Questions for you**

1. Is the 2 GiB limit documented or tested for the partners' servers, and is it 2147483648 or 2147483647 bytes (O1)? If it is the lower number, a full-size part would be rejected.
2. Where should an export be cut, and which parts get the header (O2)? I'd cut between rows and put the header in every part, so each part is a valid CSV file.
3. Does `<export name>` include `.csv` (O3)? I assumed it does.
4. Should the checksum files be uploaded, and to which directory? ADR-0022 R1 covers export files, including parts, but no rule here covers checksum files. If they go to `/inbound`, check that the partners' load scripts won't read them as orders.
5. Is @integration-lead the right owner and approver for ADR-0023? I copied that from the existing records.
