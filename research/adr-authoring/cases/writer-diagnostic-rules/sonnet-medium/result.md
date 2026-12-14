### File: docs/adr/0001-check-backup-configuration-before-connecting.md

````markdown
# Check the backup job's configuration before it connects to anything, and stop the start on a bad setting

## Status

Proposed

### Owner

`storage-lead`

### Participants and approvers

- Storage lead, `storage-lead`: owns the job and approves R1 to R7.
- SRE on call, `sre-oncall`: approves R5, because the Alertmanager rule `BackupRetentionLong` depends on its text.

## Context

`example/pg-backup` is a Go job that dumps a PostgreSQL database every night and uploads the dump to an S3-compatible
bucket. It reads and checks its configuration in `internal/config`. The repository has no earlier decision record.

An operator who sets a variable wrongly should learn which variable to fix before the job has touched PostgreSQL or the
bucket.

A plain `http://` S3 endpoint outside the cluster sends the credentials over the network in clear text. The upload still
succeeds, so nothing shows the problem.

The Alertmanager rule `BackupRetentionLong` matches the exact text `backup retention above 90 days` in the start
warning, because storage costs climb with the retention period.

## Decision

We will check `BACKUP_SCHEDULE`, `COMPRESSION`, `BACKUP_RETENTION_DAYS`, and `S3_ENDPOINT` before the job connects to
anything, and we will stop the start on a setting that fails its check.

### Terms

- **stops the start**: the process exits with code 2 before it connects to PostgreSQL or to the S3 endpoint. Code below
  the entry point, such as the checks in `internal/config`, meets it by returning an error that the entry point turns
  into that exit.
- **in-cluster host**: `<test for a host inside the cluster>`. O1 asks for the test.

### Rules

#### Order of the checks

- **R1** (`config`). The job completes the checks of `BACKUP_SCHEDULE`, `COMPRESSION`, `BACKUP_RETENTION_DAYS`, and
  `S3_ENDPOINT` before it connects to PostgreSQL or to the S3 endpoint.

#### Values of the settings

- **R2** (`config`). A `BACKUP_SCHEDULE` value that is not a valid cron expression stops the start, and the error names
  `BACKUP_SCHEDULE`. O2 asks which cron syntax is valid.
- **R3** (`config`). A `COMPRESSION` value other than `gzip`, `zstd`, or `none` stops the start, and the error names
  `COMPRESSION` and lists `gzip`, `zstd`, and `none`.
- **R4** (`config`). A `BACKUP_RETENTION_DAYS` value that is not a whole number from 1 to 365 inclusive stops the
  start, and the error names `BACKUP_RETENTION_DAYS` and the range 1 to 365.
- **R5** (`config`). When `BACKUP_RETENTION_DAYS` passes the check of R4 and is above 90, the job logs a warning whose
  message is exactly `backup retention above 90 days`, and the start continues.
- **R6** (`config`). An `S3_ENDPOINT` value with the scheme `http` and a host that is not an in-cluster host stops the
  start.

#### Report of a passed check

- **R7** (`config`). When `BACKUP_SCHEDULE`, `COMPRESSION`, `BACKUP_RETENTION_DAYS`, and `S3_ENDPOINT` all pass their
  checks, the job logs `configuration ok` before it connects to PostgreSQL or to the S3 endpoint. O3 asks whether this
  rule stays.

### Implementation notes

Adds no requirement. Keep the checks in `internal/config` and run them from one function that the entry point calls
before it opens any connection. Keep the text of the R5 warning in one constant, and put any further detail, such as the
configured number of days, in structured fields of the record.

### Justification

A check before the first connection means a bad setting causes no partial work (R1). An error that names the setting
tells the operator which variable to fix (R2, R3, R4). The R5 message is fixed because `BackupRetentionLong` matches
it, so a change of its text silences the alert. Refusing a plain `http://` endpoint outside the cluster is the only
safeguard, because the upload succeeds and the leak of the credentials stays unseen (R6).

### Alternatives considered

- **A1. Warn at start when `S3_ENDPOINT` ends with a slash.** The S3 client strips the slash anyway, and nobody has ever
  set one, so the warning would cost code and a test and prevent nothing.
- **A2. Warn at start when `S3_REGION` is empty.** The S3 client already stops the start with `region must not be
  empty`, and nobody has set the region empty, so a second diagnostic would add nothing.

## Consequences

Positive:

- A bad setting stops the job before it has dumped or uploaded anything.

Negative:

- A job that uses a plain `http://` endpoint outside the cluster, such as a MinIO on a developer machine, stops the start
  (R6).

## Open points

- **O1.** What makes a host an in-cluster host (R6)? Candidates: a host name that ends in a cluster-internal suffix such
  as `.svc`, or an address in the cluster's private ranges. The hosts or suffixes would live in one file in the
  repository, per the answer. `storage-lead` decides. Until then R6 cannot be checked.
- **O2.** Which cron syntax does R2 accept? Candidates: the standard five fields only, five fields with an optional
  seconds field, or either of those plus descriptors such as `@daily`. `storage-lead` decides.
- **O3.** Does anything read the `configuration ok` line (R7)? Candidates: yes, so the text stays in R7; no, so R7 is
  dropped and the line becomes the implementer's choice. `sre-oncall` and `storage-lead` decide.
````

### Message to the user

I wrote the record as `Proposed`. Three open points block `Accepted`: the test for an in-cluster host (O1, R6), the cron syntax (O2, R2), and whether anything reads `configuration ok` (O3, R7).

**Left out of the rules**
- **Error wording for `COMPRESSION`.** I left out the single quotes around the value, the `\t` and `\n` escaping, and the remedy line "set COMPRESSION to one of gzip, zstd, none". No program reads them, so they stay in the code. R3 keeps what the reader needs: the error names the setting and lists the three values. If you want the exact wording fixed, tell me and I will add it as a rule.
- **Run id and UTC timestamps.** `AGENTS.md` already states this for every component, and a test in `internal/log` checks it. The record doesn't repeat it.
- **Warning for an `S3_ENDPOINT` trailing slash.** The S3 client strips the slash and nobody has set one. It is listed under Alternatives considered (A1).
- **Warning for an empty `S3_REGION`.** The S3 client already stops the start with `region must not be empty`, and nobody has set it empty. It is listed under Alternatives considered (A2).

**Choices to confirm**
- R5 fixes the whole warning message as `backup retention above 90 days`, because I can't tell whether Alertmanager matches the whole message or a substring. If it matches a substring, I can relax this.
- I listed `sre-oncall` as approver of R5 only, and `storage-lead` as owner and approver of R1 to R7. Correct these if the roles differ.
- R1 covers only `BACKUP_SCHEDULE`, `COMPRESSION`, `BACKUP_RETENTION_DAYS`, and `S3_ENDPOINT`. The notes say "every setting", but the other settings have no stated check.
- I tagged every rule `config` (`internal/config`), because the repository has no reading guide to supply layer names.

**Questions**
- What should an unset `BACKUP_SCHEDULE`, `COMPRESSION`, or `BACKUP_RETENTION_DAYS` do? The notes only cover invalid values.
- Do you want a reading guide in `docs/adr/README.md`? It would map layers to paths and commit the team to ending every commit message and pull request description with the `Implements` and `Defers` trailers.

The file has no Date heading. Add it, with the acceptance date, when the record is accepted.
