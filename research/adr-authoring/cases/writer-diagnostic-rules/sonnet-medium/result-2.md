### File: docs/adr/0001-check-backup-configuration-before-connecting.md

````markdown
# The backup job checks its configuration before it connects to anything

## Status

Proposed

## Context

The backup job dumps a PostgreSQL database every night and uploads the dump to an S3-compatible bucket.
`internal/config` reads and checks its configuration.

Longer retention raises storage costs. The alert rule `BackupRetentionLong` matches the exact text
`backup retention above 90 days`.

Over plain `http://`, the S3 credentials cross the network in clear text. The upload still succeeds, so a failed run
does not reveal the exposure.

## Decision

We will check every setting of the backup job before it connects to anything, and stop the start on a value that the job
rejects.

### Terms

- **setting**: a configuration value that the job reads, such as `COMPRESSION`.
- **stops the start**: the job exits as R1 states. `internal/config` meets a rule with this outcome by returning an
  error.
- **valid cron expression**: an expression in the five-field syntax of crontab(5): minute, hour, day of month, month,
  and day of week.
- **in-cluster host**: a host name that ends in `.svc` or `.svc.cluster.local`. Every other host, including an IP
  address, is outside the cluster.

### Rules

#### Checking before connecting

- **R1** (`config`, `entrypoint`). The job checks every setting before it connects to anything. Where a check rejects a
  value, the job exits with code 2 without connecting.

#### Accepted values

- **R2** (`config`). A `BACKUP_SCHEDULE` that is unset or is not a valid cron expression stops the start, and the error
  names `BACKUP_SCHEDULE`.
- **R3** (`config`). A `COMPRESSION` that is unset or is not `gzip`, `zstd`, or `none` stops the start. The error names
  `COMPRESSION` and lists those three values.
- **R4** (`config`). A `BACKUP_RETENTION_DAYS` that is unset or is not a whole number from 1 to 365 stops the start. The
  error names `BACKUP_RETENTION_DAYS` and the range.
- **R5** (`config`). An `S3_ENDPOINT` that uses `http://` with a host outside the cluster stops the start.

#### Log records at start

- **R6** (`entrypoint`). When `BACKUP_RETENTION_DAYS` is from 91 to 365, the job logs a warning at start with the exact
  message `backup retention above 90 days`.
- **R7** (`entrypoint`). When every setting passes its check, the job logs `configuration ok` before it connects.

### Implementation notes

Adds no requirement. Have `internal/config` return errors, and let the program's entry point turn them into the exit
code.

### Justification

An error that names the setting shows the operator which variable to fix (R2, R3, R4). The job refuses a plain HTTP
endpoint outside the cluster because a successful upload would hide the exposed credentials (R5).

## Consequences

Negative:

- An installation that uploads over plain HTTP to a host outside the cluster makes no backups until its `S3_ENDPOINT`
  changes (R5). In return, the job does not send credentials to that host in clear text.

## Open points

- **O1.** Which hosts are in-cluster hosts? The record assumes names that end in `.svc` or `.svc.cluster.local`. The
  other answer under consideration also includes single-label service names, such as `minio`. @storage-lead decides.
  Affects R5.
- **O2.** Does a program match the text `configuration ok`? If one does, the exact text stays in R7. If none does, the
  wording belongs to the code, and R7 requires at most a log record that reports the passed check. @sre-oncall checks
  for readers, and @storage-lead decides. Affects R7.
- **O3.** Is a macro such as `@daily` a valid cron expression? The record assumes that only the five-field syntax is
  valid. The other answer is that macros are valid too. @storage-lead decides. Affects R2.
- **O4.** Does an unset `BACKUP_SCHEDULE`, `COMPRESSION`, or `BACKUP_RETENTION_DAYS` stop the start, or does the job
  use a default? The record assumes that it stops the start. @storage-lead decides. Affects R2, R3, and R4.
````

### Message to the user

I wrote ADR-0001 as `Proposed`. ADR-0001 O1, ADR-0001 O2, ADR-0001 O3, and ADR-0001 O4 block acceptance. Each rests on a question the notes don't answer, so please take them to @storage-lead.

**Left out of the record.** Tell me if you want any of these kept:

- **Error wording:** the `invalid value for COMPRESSION: '<value>'` format, the quoting and escaping, and the remedy line. No program reads them, so they belong in the code. The record only requires what the error names.
- **Run id and UTC timestamps:** `AGENTS.md` already requires them of every component, and a test in `internal/log` checks both.
- **Trailing-slash warning for `S3_ENDPOINT` (@sre-oncall's request):** the S3 client strips the slash, and nobody has ever set one.
- **Empty `S3_REGION` warning (@sre-oncall's request):** the S3 client already stops the start, and nobody has set it empty.

**Questions and checks:**

- Does the S3 client's `region must not be empty` failure exit with code 2 before any connection? If it doesn't, the code falls short of ADR-0001 R1 for that setting.
- What happens to an `S3_ENDPOINT` with no scheme? If the client sends it over plain HTTP, ADR-0001 R5 should cover it too.
- Should the error for a refused endpoint name `S3_ENDPOINT`? I'd recommend it, but the notes don't say, so ADR-0001 R5 doesn't require it.
- The notes call `BackupRetentionLong` an Alertmanager rule. Alertmanager routes alerts but doesn't match log text itself, so ask @sre-oncall where the matching rule lives (for example, in the Loki ruler).
- Do you want a reading guide in `docs/adr/README.md`? It would commit the team to ending every commit message and pull request description for the mapped code with `Implements` and `Defers` trailers. I haven't added one.
