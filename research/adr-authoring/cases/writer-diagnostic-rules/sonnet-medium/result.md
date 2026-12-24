### File: docs/adr/0001-check-backup-job-configuration-before-connecting.md

````markdown
# Check every setting of the backup job before it connects to anything

## Status

Proposed

## Context

The backup job dumps a PostgreSQL database every night and uploads the dump to an S3-compatible bucket. It reads and
checks its configuration in `internal/config`.

A higher `BACKUP_RETENTION_DAYS` raises storage costs. The Alertmanager rule `BackupRetentionLong` matches the exact
text of the job's warning about long retention.

With a plain `http://` endpoint, the S3 credentials cross the network in clear text and the upload still succeeds.

## Decision

We will check every setting of the backup job before it connects to anything, stop the start when a setting fails its
check, and log the warning and the success message that this record defines.

### Terms

- **stops the start**: the job exits before it connects to anything. Code below the entry point meets this by returning
  an error.
- **in-cluster host**: <test that decides whether a host is inside the cluster>.

### Rules

#### All settings

- **R1** (`internal/config`). The job checks every setting before it connects to anything.
- **R2** (`entry point`). A setting that fails its check stops the start with exit code 2.

#### Individual settings

- **R3** (`internal/config`). A `BACKUP_SCHEDULE` that is not a valid cron expression stops the start, and the error
  names `BACKUP_SCHEDULE`.
- **R4** (`internal/config`). A `COMPRESSION` value other than `gzip`, `zstd`, or `none` stops the start, and the error
  names `COMPRESSION` and lists those three values.
- **R5** (`internal/config`). A `BACKUP_RETENTION_DAYS` value other than a whole number from 1 to 365 stops the start,
  and the error names `BACKUP_RETENTION_DAYS` and the range.
- **R6** (`internal/config`). When `BACKUP_RETENTION_DAYS` is from 91 to 365, the job logs a warning at start with the
  message `backup retention above 90 days`.
- **R7** (`internal/config`). An `S3_ENDPOINT` that uses plain `http://` with a host other than an in-cluster host stops
  the start, and the error names `S3_ENDPOINT`.

#### Successful check

- **R8** (`internal/config`). When every setting passes its check, the job logs `configuration ok` before it connects to
  anything.

### Justification

Plain `http://` to a host outside the cluster stops the start because nobody would notice the exposed credentials from
the result of the upload (R7). A retention above 90 days is allowed but draws a warning because of its storage cost
(R5, R6).

## Consequences

Negative:

- An installation that uploads over plain `http://` to a host outside the cluster no longer starts (R7).
- Rewording the retention warning requires a matching change to `BackupRetentionLong` (R6).

## Open points

- **O1.** How does the job decide that a host is an in-cluster host? Proposed answers: the host name ends in `.svc` or
  `.svc.cluster.local`, or the host is listed in a file in the repository. @storage-lead decides. Affects R7.
- **O2.** Must the error for a rejected `S3_ENDPOINT` name the setting? R7 assumes that it must. @storage-lead decides.
  Affects R7.
- **O3.** Does any program match the text `configuration ok`? If one does, the exact text stays in R8. If none does, the
  wording is left to the code. @storage-lead decides.
- **O4.** What happens when `BACKUP_SCHEDULE`, `COMPRESSION`, or `BACKUP_RETENTION_DAYS` is unset? The answers are that
  the unset setting stops the start, or that the job uses a default. @storage-lead decides. Affects R3, R4, and R5.
````

### Message to the user

I wrote the record as `Proposed`. It can't be accepted until these questions are answered (@storage-lead decides):

1. **In-cluster hosts (ADR-0001 O1):** how should the job tell whether an `S3_ENDPOINT` host is inside the cluster? The notes don't say, so ADR-0001 R7 depends on a placeholder.
2. **Endpoint error (ADR-0001 O2):** should the error name `S3_ENDPOINT`? I assumed yes.
3. **`configuration ok` (ADR-0001 O3):** does any program read this line? @sre-oncall may be able to check.
4. **Unset settings (ADR-0001 O4):** do the schedule, compression, and retention settings have defaults, or does leaving one unset stop the start?

I left these out of the record:

- **Run id and UTC timestamps:** `AGENTS.md` already requires both for every component, and a test in `internal/log` checks them.
- **Warning for a trailing slash in `S3_ENDPOINT`:** the S3 client strips the slash, and nobody has ever set one.
- **Warning for an empty `S3_REGION`:** the S3 client already stops the start with `region must not be empty`.
- **Exact `COMPRESSION` error text, quoting, escaping, and remedy line:** only people read these, so the wording belongs in the code. ADR-0001 R4 keeps what the error must tell them.

If @sre-oncall still wants either warning after hearing this, I can add it.

Please also check where `BackupRetentionLong` is defined. Alertmanager routes alerts but doesn't read logs itself, so the text match is probably in the rule or pipeline that raises the alert.
