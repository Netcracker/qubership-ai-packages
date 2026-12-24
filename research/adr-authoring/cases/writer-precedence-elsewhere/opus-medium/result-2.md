## Request 1

### File: docs/adr/0023-split-an-export-larger-than-2-gib.md

````markdown
# Split an export larger than 2 GiB into parts with a checksum file each

## Status

Proposed

### Owner

`<GitHub account of the owner>`

### Participants and approvers

- `<role>`, `<GitHub account>`: approves the rules.

### Related ADRs

- [ADR-0021: Write one export file per partner and run, unless the export is split into parts](0021-one-export-file-per-run.md)
- [example/partner-contracts ADR-0007: Deliver one file per partner and night](https://github.com/example/partner-contracts/blob/main/docs/adr/0007-one-file-per-night.md)

## Context

The SFTP servers of some partners cap a file at 2 GiB. A larger export cannot be delivered to those partners as a
single file.

## Decision

We will split an export larger than 2 GiB into numbered parts of at most 2 GiB each, and write a checksum file for each
part.

### Terms

- **export**: the CSV content that a run produces for one partner: the header line and all orders of that partner in
  the run.
- **export name**: the whole file name, `.csv` included, that ADR-0021 R1 defines for a partner and run.
- **part**: one of the export files into which a run splits one export under R1.
- **2 GiB**: 2147483648 bytes.

### Rules

#### Parts

- **R1** (`export`). A run writes an export larger than 2 GiB as parts of at most 2 GiB each, in place of a single
  export file.
- **R2** (`export`). The parts of an export are named `<export name>.part01`, `<export name>.part02`, and so on, with
  two-digit numbers that follow the order of the content.
- **R3** (`export`). The parts of an export, joined in the order of their numbers, are byte for byte the export.

#### Checksum files

- **R4** (`export`). For each part, the run writes one checksum file, `<part name>.sha256`, that holds the SHA-256 of
  that part.

### Implementation notes

Adds no requirement. Cut the export at the end of a line where possible, so that no order and no multi-byte character
is divided between two parts. A part then usually ends a little below 2 GiB.

### Justification

A part of at most 2 GiB fits under the cap of the partners' servers (R1). For that reason R1 wins over ADR-0021 R2, on
the number of export files, for an export above that size. The numbers in the names give the order in which a partner
joins the parts (R2), and joining them restores the export without any editing (R3). With a checksum file per part, a
partner can verify one part, and fetch it again, without the others (R4).

### Alternatives considered

- **A1. Write the export as a single file whatever its size.** Rejected by R1: a server that caps a file at 2 GiB
  cannot take a larger one. This reverses the earlier answer of ADR-0021 R2 for such an export.

## Consequences

Negative:

- A partner whose export exceeds 2 GiB has to change a load script that picks up one file, so that it joins the parts
  (R1, R3). This applies also to a partner whose server has no cap. In return, every partner gets a large export in the
  same form.
- Two-digit part numbers cover an export of up to 198 GiB (R1, R2).

Follow-ups:

- Ask the partner-relations team to replace example/partner-contracts ADR-0007 R3, on the number of order files per
  night, with a rule that allows for the parts of a split export.

## Open points

- **O1.** Is a part a plain slice of the export, or a CSV file that a partner can load by itself? The record assumes a
  slice, so only the first part has the header line. The other answer repeats the header line in every part. The owner
  of this record decides. Affects R3.
````

### File: docs/adr/0021-one-export-file-per-run.md

````markdown
# Write one export file per partner and run, unless the export is split into parts

## Status

Proposed

### Owner

@integration-lead

### Participants and approvers

- Integration lead, @integration-lead: approves the rules.

### Related ADRs

- [example/partner-contracts ADR-0007: Deliver one file per partner and night](https://github.com/example/partner-contracts/blob/main/docs/adr/0007-one-file-per-night.md)
- [ADR-0023: Split an export larger than 2 GiB into parts with a checksum file each](0023-split-an-export-larger-than-2-gib.md)

## Context

Partners load the export into their own systems with a script that picks up one file per night.

## Decision

We will write all orders of a partner and run into one export file, unless ADR-0023 R1 splits the export into parts.

### Rules

#### Export files

- **R1** (`export`). The export file of a partner and run is named `<partner id>-<run date>.csv`. Exception: the parts
  of a split export take their names from ADR-0023 R2. The exception holds only while ADR-0023 R2 binds the change.
- **R2** (`export`). Each run writes exactly one export file per partner, whatever its size. Exception: an export that
  ADR-0023 R1 splits into parts. The exception holds only while ADR-0023 R1 binds the change.
- **R3** (`export`). A run for a partner with no orders writes an export file with the header line only.

### Justification

The partners' load scripts expect one file (R2), and an empty file tells them the run happened (R3).
````

### Message to the user

I added ADR-0023 as `Proposed` and edited ADR-0021 so that the split wins. **It still contradicts two rules outside this branch: one in the partner contracts and one in pull request #152.**

**Changes to ADR-0021**
- ADR-0021 R2, on the number of export files, has an exception for an export that ADR-0023 R1 splits.
- ADR-0021 R1, on the file name, has an exception for the part names of ADR-0023 R2.
- Both exceptions apply only while the ADR-0023 rule they name binds. Under your guide's default, that means once ADR-0023 is accepted.
- I corrected the title and the Decision sentence, and linked ADR-0023.

**Conflicts to resolve outside this branch**
- **Partner contracts:** example/partner-contracts ADR-0007 R3 allows exactly one order file per night, so a split export breaks it. That record is accepted, so the partner-relations team needs a new record that replaces the rule. The new rule should keep one file for exports up to 2 GiB and allow parts above that. I listed this as a follow-up, and suggest not accepting ADR-0023 before it is settled.
- **Pull request #152:** ADR-0024 R1 requires exactly one checksum file per partner and run, which contradicts ADR-0023 R4 for a split export. ADR-0024 R1 needs this exception: "Exception: the checksum files of a split export follow ADR-0023 R4. The exception holds only while ADR-0023 R4 binds the change." Its title and Decision sentence may need the same correction. If #152 merges first, make that edit on this branch.

**Pull request #140** also edits ADR-0021, so expect a possible merge conflict. Keep both sides; I left the number R4 free for its UTF-8 rule. That rule would also apply to each part, so a cut inside a multi-byte character would break it. ADR-0023 recommends cutting at line ends, which avoids this.

**Questions for you**
1. Who owns and approves ADR-0023? I left placeholders. Is it @integration-lead, as in the other two records?
2. Is a part a plain slice that partners join back together, or a CSV file with its own header line? I assumed a slice (ADR-0023 R3). This is open point ADR-0023 O1, which blocks acceptance.
3. Should the checksum files be uploaded to `/inbound`? ADR-0022 R1 covers export files, which includes the parts, but no rule covers uploading checksum files. If yes, I suggest adding that rule to ADR-0022.
4. How does a partner know that all parts have arrived? Each part appears separately, and nothing states how many there are. One option is a small file listing the parts, uploaded last.
5. Do the partners' servers accept a file of exactly 2147483648 bytes? Some systems stop one byte lower, at 2147483647, and the limit in ADR-0023 R1 would then have to be lower.

You gave no reason for having one checksum file per part, so the one in the Justification is mine: a partner can verify and refetch a single part. Please correct it if yours differs.
