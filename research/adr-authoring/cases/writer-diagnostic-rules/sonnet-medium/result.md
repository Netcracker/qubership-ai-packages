### File: docs/adr/0001-check-backup-job-configuration-before-connecting.md

````markdown
# Check every setting of the backup job before it connects

## Status

Proposed

## Context

The backup job dumps a PostgreSQL database every night and uploads the dump to an S3-compatible bucket. It reads and
checks its configuration in `internal/config`.

Two risks are hard to see from a successful run:

- With a plain `http://` endpoint outside the cluster, the upload succeeds while the credentials cross the network in
  clear text.
- Long retention raises storage costs.

The Alertmanager rule `BackupRetentionLong` matches the exact text `backup retention above 90 days`.

## Decision

We will check every setting of the backup job before it connects to anything, and stop the start on a setting that fails
its check.

### Terms

- **setting**: an environment variable that configures the backup job.
- **stops the start**: the process exits with code 2 before it opens any network connection.
- **cron expression**: five time and date fields, in the syntax that POSIX `crontab` defines.
- **in-cluster host**: a host that meets `<test for an in-cluster host>`.

### Rules

#### All settings

- **R1** (`internal/config`). The job checks every setting before it opens a network connection. A setting that fails its
  check stops the start, and the error names that setting.

#### Values

- **R2** (`internal/config`). A `BACKUP_SCHEDULE` value that is not a cron expression stops the start.
- **R3** (`internal/config`). A `COMPRESSION` value other than `gzip`, `zstd`, or `none` stops the start, and the error
  lists those three values.
- **R4** (`internal/config`). A `BACKUP_RETENTION_DAYS` value that is not a whole number from 1 to 365 stops the start,
  and the error names that range.
- **R5** (`internal/config`). An `S3_ENDPOINT` value that uses `http://` with a host other than an in-cluster host stops
  the start.

#### Log records

- **R6** (`internal/config`). When `BACKUP_RETENTION_DAYS` is above 90 and at most 365, the job logs a warning at start
  that contains the exact text `backup retention above 90 days`.
- **R7** (`internal/config`). When every setting passes its check, the job logs `configuration ok` before it opens a
  network connection.

### Justification

A successful upload does not reveal that the credentials crossed the network in clear text, so the job stops the start
instead of relying on someone to notice (R5).

Retention from 91 to 365 days is valid but costs more in storage, so the job warns and continues (R6).

## Consequences

Negative:

- An installation that uses `http://` with a host other than an in-cluster host makes no backup until its `S3_ENDPOINT`
  is changed (R5). In return, the job does not send credentials to that host in clear text.

## Open points

- **O1.** Which test makes a host an in-cluster host (R5)? Possible answers: the name ends in `.svc` or
  `.svc.cluster.local`; that test, plus single-label service names; or the host is listed in a file in the repository.
  @storage-lead decides.
- **O2.** Does any program read the text `configuration ok` (R7)? If one does, the exact text stays in R7. If none does,
  the wording is left to the code. @storage-lead decides after the readers of the job's logs are checked.
- **O3.** Does `BACKUP_SCHEDULE` accept only five-field cron expressions, which this record assumes, or also forms such
  as `@daily` or a seconds field (R2)? @storage-lead decides.
- **O4.** When `BACKUP_SCHEDULE`, `COMPRESSION`, or `BACKUP_RETENTION_DAYS` is unset, does the job stop the start or use
  a default (R2, R3, R4)? @storage-lead decides.
````

### Message to the user

I drafted the ADR as `Proposed`. It can't be `Accepted` until these questions, recorded as its open points, are answered and the team signs off:

1. **In-cluster host (ADR-0001 R5):** how should the job decide that a host is inside the cluster? The record has a placeholder for this test.
2. **`configuration ok` (ADR-0001 R7):** does any dashboard, alert, or script read this line?
3. **Cron syntax (ADR-0001 R2):** I assumed five fields only. Should `@daily` or a seconds field be accepted too?
4. **Unset values (ADR-0001 R2, ADR-0001 R3, ADR-0001 R4):** should an unset variable stop the start, or is there a default?

I left these items from the notes out of the rules:

- **Exact wording of the `COMPRESSION` error, its quoting and escaping, and the remedy line:** no program reads them, so they can change in the code without a new ADR. The record still requires the error to name the setting and list the three values.
- **Run id and UTC timestamps:** `AGENTS.md` already requires both for every component, and a test in `internal/log` checks them.
- **Warning for a trailing slash in `S3_ENDPOINT`:** the S3 client strips the slash, and nobody has ever set one.
- **Warning for an empty `S3_REGION`:** the S3 client already stops the start with `region must not be empty`.

If you want either warning anyway, tell me and I'll add it.

Please also check two things:

- **Empty `S3_REGION`:** ADR-0001 R1 requires exit code 2 and an error that names the setting. The client's message does not say `S3_REGION`, and the notes don't give its exit code, so the code may need to check this itself.
- **`BackupRetentionLong`:** Alertmanager routes alerts and does not read logs itself. The expression that matches the text is probably in a log-based alerting rule, such as one in the Loki ruler. It's worth confirming where it is before anyone changes that log line.

I also applied "the error names the setting" to every setting, including `S3_ENDPOINT`, although the notes say it only for some.
