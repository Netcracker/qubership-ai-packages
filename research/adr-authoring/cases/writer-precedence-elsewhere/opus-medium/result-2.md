## Request 1

### File: docs/adr/0023-split-exports-larger-than-2-gib.md

````markdown
# Split an export larger than 2 GiB into parts, each with its own checksum file

## Status

Proposed

### Owner

<GitHub account of the owner>

### Participants and approvers

- <role>, <GitHub account>: approves the rules.

### Related ADRs

- [ADR-0021: Write one export file per partner and run, except where an export is split into parts](0021-one-export-file-per-run.md)
- [example/partner-contracts ADR-0007: Deliver one file per partner and night](https://github.com/example/partner-contracts/blob/main/docs/adr/0007-one-file-per-night.md)

## Context

The SFTP servers of some partners cap a file at 2 GiB, so those partners cannot take a larger export as one file.

## Decision

We will split an export larger than 2 GiB into numbered parts of at most 2 GiB each, and write a checksum file for each
part.

### Terms

- **export**: the CSV data of one partner and run, header line included.
- **export name**: the file name in the format of ADR-0021 R1, including `.csv`.
- **part**: an export file that holds one piece of an export that R1 splits. A checksum file is not a part.

### Rules

#### Parts

- **R1** (`export`). An export larger than 2 GiB (2147483648 bytes) is written as parts of at most 2 GiB each, and not
  as one file.
- **R2** (`export`). A part is named `<export name>.part<number>`, where the number counts the parts of the export from
  1 in the order of their data and is padded with zeros to at least two digits: `.part01`, `.part02`, and so on.
- **R3** (`export`). Concatenating all parts of an export in the order of their numbers yields the export byte for byte.

#### Checksum files

- **R4** (`export`). For each part, the run writes a checksum file named `<part name>.sha256` that holds the SHA-256 of
  that part.

### Justification

A part of at most 2 GiB fits under the cap of the partners' servers (R1). The numbers give a partner the order in which
to join the parts (R2), and joining them needs no knowledge of CSV (R3). With a checksum per part, a partner can verify
each part before joining them (R4).

### Alternatives considered

- **A1. Write one export file, whatever its size.** Rejected by R1: a server that caps a file at 2 GiB does not take a
  larger export.

## Consequences

Negative:

- A partner whose export exceeds 2 GiB has to join the parts before loading them, even where its own server has no cap
  (R1, R3). In return, every partner gets large exports in the same form.

Follow-ups:

- Ask the partner-relations team to replace
  example/partner-contracts ADR-0007 R3, on the number of order files a partner receives per night, with a rule that
  allows the parts of a split export.
- Tell the partners how parts are named and joined, so that they can adapt load scripts that pick up one file per night.

## Open points

- **O1.** Is a part a plain slice of the export, or a CSV file that can be loaded on its own? R3 assumes a plain slice.
  The alternative is that each part ends at the end of a row and repeats the header line. The owner of this record
  decides. Affects R3.
- **O2.** What does a checksum file contain: the hexadecimal digest alone, or a line in the format of `sha256sum`, with
  the digest and the part name? The owner of this record decides. Affects R4.
````

### File: docs/adr/0021-one-export-file-per-run.md

````markdown
# Write one export file per partner and run, except where an export is split into parts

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

We will write all orders of a partner and run into one export file, except where R2 allows parts.

### Rules

#### Export files

- **R1** (`export`). The export file of a partner and run is named `<partner id>-<run date>.csv`, except that a part of a
  split export is named as ADR-0023 R2 says. The exception holds only while ADR-0023 R2 binds the change.
- **R2** (`export`). Each run writes exactly one export file per partner, whatever its size, except for an export that
  ADR-0023 R1 splits into parts. The exception holds only while ADR-0023 R1 binds the change.
- **R3** (`export`). A run for a partner with no orders writes an export file with the header line only.

### Justification

The partners' load scripts expect one file (R2), and an empty file tells them the run happened (R3).
````

### Message to the user

I added ADR-0023 as `Proposed`. It splits an export larger than 2 GiB into parts, each with its own checksum file. It conflicts with rules in another repository and in two open pull requests, which this branch can't fix.

**Edits to ADR-0021**

ADR-0021 is still `Proposed`, so I edited it in place:
- **Rules:** ADR-0021 R2 (one file per run) and ADR-0021 R1 (the file name) now have exceptions for split exports. Each exception applies only while the ADR-0023 rule it points to is binding.
- **Title and Decision sentence:** I corrected both to match, and added a link to ADR-0023.

ADR-0022 needs no change. A part is an export file, so ADR-0022 R1 already sends it to `/inbound`.

**Conflicts to resolve elsewhere**

- **`example/partner-contracts`:** example/partner-contracts ADR-0007 R3 allows exactly one order file per partner and night, and that record is `Accepted`. The partner-relations team would need a new record that replaces the rule with one allowing the parts of a split export. Until then, it contradicts ADR-0023 R1. I listed this as a follow-up in ADR-0023.
- **#152:** ADR-0024 R1 requires exactly one checksum file per partner, which contradicts ADR-0023 R4. It needs an exception in #152, for example: "except for an export that ADR-0023 R1 splits, whose checksum files ADR-0023 R4 decides. The exception holds only while ADR-0023 R4 binds the change."
- **#140:** This also edits ADR-0021, so watch for a merge conflict and keep both sets of edits. Its new ADR-0021 R4 requires every export file to be UTF-8, but ADR-0023 R3 lets a part end in the middle of a multi-byte character. ADR-0021 R4 needs an exception for parts while ADR-0023 R3 binds, unless you choose to cut only at row ends (question 2).

**Questions**

1. Who owns ADR-0023, and who approves it? I left visible placeholders for both, to be filled in before the merge.
2. Is a part a plain slice of the export, or a CSV file that can be loaded on its own, with whole rows and a repeated header? I assumed a plain slice, so joining the parts restores the export exactly (ADR-0023 R3 and ADR-0023 O1).
3. Does a checksum file hold only the digest, or a `sha256sum` line with the part name (ADR-0023 O2)? #152 leaves the same question open, so both should use the same answer.
4. Do the partners' servers accept a file of exactly 2 GiB (2147483648 bytes)? Some systems stop one byte short of that. If any of these do, the limit in ADR-0023 R1 must be lower.
5. Should checksum files also be uploaded to `/inbound`? ADR-0022 R1 covers only export files, so no rule requires it. If yes, I suggest adding a rule to ADR-0022.
6. How does a partner know that all parts have arrived? Nothing announces the number of parts, so a script could load an incomplete set. If that matters, ADR-0023 needs another rule, such as a final marker file.

I read `<export name>` as including `.csv`, so a part is named like `<partner id>-<run date>.csv.part01`. Tell me if you meant the name without the extension.

ADR-0023 can't be accepted until questions 2 and 3 are settled.
