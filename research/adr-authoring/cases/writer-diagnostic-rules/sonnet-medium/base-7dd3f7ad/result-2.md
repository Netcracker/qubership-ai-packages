### File: docs/adr/0001-check-backup-configuration-before-connecting.md

````markdown
# Check every setting of the backup job before it connects to anything

## Status

Proposed

### Owner

`storage-lead`

### Participants and approvers

- Storage lead, `storage-lead`: owns the job and approves R1 to R8.
- SRE on call, `sre-oncall`: owns the `BackupRetentionLong` alert rule and approves R6.

## Context

`example/pg-backup` is a Go job that dumps a PostgreSQL database every night and uploads the dump to an S3-compatible
bucket. `internal/config` reads and checks its configuration.

Storage costs climb with the retention period, so the job warns when `BACKUP_RETENTION_DAYS` is high. The Alertmanager
rule `BackupRetentionLong` matches the exact text `backup retention above 90 days` in that warning.

A plain `http://` endpoint sends the S3 credentials over the network in clear text. The upload still succeeds, so
nothing signals the exposure.

The S3 client strips a trailing slash from `S3_ENDPOINT`. It also stops the start with `region must not be empty` when
`S3_REGION` is empty. Nobody has set either value in the way that would matter.

## Decision

We will check every setting of the backup job before it connects to anything, and we will stop the start on a setting
that is invalid or that sends credentials in clear text outside the cluster.

### Terms

- **setting**: an environment variable that the job reads.
- **connect**: to open a connection to PostgreSQL or to the S3 endpoint.
- **stops the start**: the process exits before it connects. A library below the entry point meets this by returning an
  error to the entry point.
- **valid cron expression**: an expression in `<cron dialect>` (O2).
- **in-cluster host**: `<definition of an in-cluster host>` (O1).
- **external host**: any host that is not an in-cluster host.

### Rules

#### When the checks run

- **R1** (`config`, `entrypoint`). The job checks every setting it reads against the rules for that setting in this
  record, and it finishes these checks before it connects.
- **R2** (`entrypoint`). Where the job stops the start because of a setting, the process exits with code 2.
- **R8** (`config`). Where no setting stops the start, the job logs `configuration ok` before it connects.

#### Values of the settings

- **R3** (`config`). A `BACKUP_SCHEDULE` that is not a valid cron expression stops the start, and the error names
  `BACKUP_SCHEDULE`.
- **R4** (`config`). A `COMPRESSION` other than `gzip`, `zstd`, or `none` stops the start, and the error names
  `COMPRESSION` and lists `gzip`, `zstd`, and `none`.
- **R5** (`config`). A `BACKUP_RETENTION_DAYS` that is not a whole number from 1 to 365 inclusive stops the start, and
  the error names `BACKUP_RETENTION_DAYS` and the range 1 to 365.
- **R6** (`config`). Where `BACKUP_RETENTION_DAYS` is a whole number from 91 to 365, the job logs a warning whose message
  contains the exact text `backup retention above 90 days`, and the start continues.
- **R7** (`config`). An `S3_ENDPOINT` with the scheme `http://` and an external host stops the start.

### Justification

An error that names the setting tells the operator which variable to fix, and a range or a value list tells them what
to set it to (R3, R4, R5). The exact warning text stays because `BackupRetentionLong` matches it (R6). A plain `http://`
endpoint outside the cluster stops the start because the upload would succeed and nobody would see that the credentials
travel in clear text (R7).

### Alternatives considered

- **A1. Log a warning for an `http://` endpoint with an external host, and continue.** Rejected by R7: the upload
  succeeds, so a warning in the log is the only sign, and nobody reads it.
- **A2. Reword the retention warning.** Rejected by R6: the `BackupRetentionLong` rule would stop matching.

## Consequences

Negative:

- A job whose `S3_ENDPOINT` is plain `http://` to an external host stops at start (R7), although its uploads would
  succeed.
- A change to the text of the retention warning needs a matching change to the `BackupRetentionLong` rule (R6).

## Open points

- **O1.** What is an in-cluster host (R7)? Options: a named set kept in one file in the repository, or a test such as
  the cluster's DNS suffix. `storage-lead` decides. Until then R7 gives `Cannot tell` for every endpoint.
- **O2.** Which cron syntax does R3 accept: five fields, five or six fields with seconds, or also descriptors such as
  `@daily`? `storage-lead` decides.
- **O3.** Does an unset setting stop the start, or does it take a default (R3, R4, R5, R7)? The notes do not say.
  `storage-lead` decides.
- **O4.** Does anything read the line `configuration ok` (R8)? If nothing does, R8 describes what the code happens to do
  and should be dropped. `storage-lead` and `sre-oncall` decide.
- **O5.** `sre-oncall` asked for a start warning when `S3_ENDPOINT` ends with a slash, and for one when `S3_REGION` is
  empty. The S3 client strips the slash and already stops the start for an empty region. Adopt either as a rule, or
  leave both out? `storage-lead` decides. No rule exists for either until then.
````

### Message to the user

I wrote the ADR as `docs/adr/0001-check-backup-configuration-before-connecting.md`. The repository has no records, so I used the full template and the default location. The status is `Proposed` and the Date heading is left out. Five open points block acceptance.

**Questions for you or `storage-lead`:**
- **O1, external host:** The notes say "outside the cluster" without a test. R7 has a placeholder until someone gives a definition. I suggest a named set in one file in the repository.
- **O2, cron syntax:** Which cron syntax counts as valid? The choices are five fields, six fields with seconds, or descriptors such as `@daily`.
- **O3, unset settings:** Does an unset setting stop the start, or does it take a default? The notes don't say.
- **O4, `configuration ok`:** Does anything read that line? If nothing does, R8 only describes what the code happens to do, and I would drop it.
- **O5, `sre-oncall`'s two requests:** The notes give no outcome for the trailing-slash warning on `S3_ENDPOINT` or the empty-`S3_REGION` warning. I wrote no rules for them and left the question open. The S3 client already covers both cases, and I recorded that as a fact in Context.

**What I left out on purpose:**
- **Run id and UTC timestamps:** `AGENTS.md` already requires both, and a test in `internal/log` checks them. The convention already settles them, so this record has no rule for them.
- **Exact wording of the `COMPRESSION` error:** The quoting and the `\t` and `\n` escaping are what the code does today. Only people read those lines, so R4 requires only that the error names the setting and lists the three values.

**Assumptions to check:**
- **Approvers:** I listed `sre-oncall` as approver of R6 because they own the alert rule that matches its text. Change that if it's wrong.
- **Layer tags:** The repository has no reading guide, so `config` and `entrypoint` are my names. `config` is `internal/config`. `entrypoint` is the code that sets the exit code, and I don't know its path.
- **Environment variables:** I treated "setting" as an environment variable, based on the notes' wording ("which variable to fix").
- **No Confirmation section:** I know of no tests for these rules yet, so I left the section out.

**Reading guide:** I didn't add one. A guide would commit the team to ending every commit message and pull request description with `Implements` and `Defers` trailers for code under the records. Do you want me to add it?
