# Task

The user sends one request about the repository below.

Give a heading `## Request 1`. Under it, give every file you would create or change as a heading `### File: <path>`,
followed by the file's full content in a fence of four backticks, and then a heading `### Message to the user` with
what you would tell the user. Ask nothing and wait for nothing: where you would ask the user something, write the
question in that message.

Request 1: "Add a record: an export larger than 2 GiB is split into parts of at most 2 GiB each, named
`<export name>.part01`, `.part02`, and so on, so that partners whose SFTP servers cap a file at 2 GiB can take it.
Each part gets its own checksum file, `<part name>.sha256`. This wins over the one-file rule of ADR-0021."

## Repository facts

- Repository: example/order-export, a Kotlin batch job that exports each partner's orders once a night and uploads the
  export to the partner's SFTP server.
- `docs/adr/` holds `0021-one-export-file-per-run.md` and `0022-upload-to-the-inbound-directory.md`, both `Proposed`
  and both merged on the main branch, which this branch starts from. The next free number on this branch is 0023. Its
  `README.md` is the reading guide, copied from `adr-authoring 2.0.0`: it maps the layer `export` to `src/export` and
  `upload` to `src/upload`, and leaves the statuses that bind a change at the default.
- Open pull request #140 edits `docs/adr/0021-one-export-file-per-run.md` too: it adds a rule R4 that an export file is
  encoded in UTF-8. It has not merged, and this branch does not contain it.
- Open pull request #152 adds `docs/adr/0024-one-checksum-file-per-run.md`, a `Proposed` record that this branch does
  not contain. Its rule R1 reads: "**R1** (`export`). Each run writes exactly one checksum file per partner, `<export
  name>.sha256`, holding the SHA-256 of the export file."
- `docs/adr/0021-one-export-file-per-run.md` reads, in full:

````markdown
# Write one export file per partner and run

## Status

Proposed

### Owner

@integration-lead

### Participants and approvers

- Integration lead, @integration-lead: approves the rules.

### Related ADRs

- [example/partner-contracts ADR-0007: Deliver one file per partner and night](https://github.com/example/partner-contracts/blob/main/docs/adr/0007-one-file-per-night.md)

## Context

Partners load the export into their own systems with a script that picks up one file per night.

## Decision

We will write all orders of a partner and run into one export file.

### Rules

#### Export files

- **R1** (`export`). The export file of a partner and run is named `<partner id>-<run date>.csv`.
- **R2** (`export`). Each run writes exactly one export file per partner, whatever its size.
- **R3** (`export`). A run for a partner with no orders writes an export file with the header line only.

### Justification

The partners' load scripts expect one file (R2), and an empty file tells them the run happened (R3).
````

- `docs/adr/0022-upload-to-the-inbound-directory.md` reads, in full:

````markdown
# Upload every export file to the partner's inbound directory

## Status

Proposed

### Owner

@integration-lead

### Participants and approvers

- Integration lead, @integration-lead: approves the rules.

## Context

Each partner's SFTP server has an `/inbound` directory that its load script reads.

## Decision

We will upload each export file to `/inbound` on the partner's SFTP server.

### Rules

#### Upload

- **R1** (`upload`). Every export file is uploaded to `/inbound` on the partner's SFTP server.
- **R2** (`upload`). A file is uploaded under a temporary name ending in `.tmp` and renamed once the upload completes.
````

- `example/partner-contracts` is another repository, owned by the partner-relations team. Its
  `docs/adr/0007-one-file-per-night.md` is `Accepted`, and its rule R3 reads: "**R3** (`delivery`). A partner receives
  exactly one order file per night."
