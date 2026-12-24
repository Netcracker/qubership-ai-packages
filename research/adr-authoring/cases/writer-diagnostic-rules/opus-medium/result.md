### File: docs/adr/0001-check-configuration-before-connecting.md

````markdown
# Check every setting before the backup job connects, and stop the start on a bad one

## Status

Proposed

## Context

The backup job dumps a PostgreSQL database every night and uploads the dump to an S3-compatible bucket. Operators
configure it through environment variables, which `internal/config` reads and checks.

Storage costs climb with the retention period. The Alertmanager rule `BackupRetentionLong` matches the exact text
`backup retention above 90 days` in the job's log, as @sre-oncall reported at the meeting on 2026-12-10.

An upload over plain `http://` sends the S3 credentials in clear text and still succeeds.

## Decision

We will check every setting before the backup job connects to anything, and stop the start when a setting is bad.

### Terms

- **setting**: an environment variable that configures the backup job, such as `BACKUP_SCHEDULE`.
- **stops the start**: the process exits before it opens a network connection. `internal/config` meets a rule that
  stops the start by returning an error to the entry point.
- **host outside the cluster**: any host other than `<in-cluster hosts>`.

### Rules

#### Start

- **R1** (`entry point`). Every check that the job makes on the value of a setting finishes before the job opens its
  first network connection, whether to PostgreSQL, to the S3 endpoint, or to any other host.
- **R2** (`entry point`). A setting whose value fails a check stops the start with exit code 2.
- **R3** (`config`). When every setting passes its checks, the job logs `configuration ok` before it opens its first
  network connection.

#### Schedule and compression

- **R4** (`config`). A `BACKUP_SCHEDULE` value that is not a valid cron expression stops the start, and the error names
  `BACKUP_SCHEDULE`.
- **R5** (`config`). A `COMPRESSION` value other than `gzip`, `zstd`, or `none` stops the start, and the error names
  `COMPRESSION` and lists the three accepted values.

#### Retention

- **R6** (`config`). A `BACKUP_RETENTION_DAYS` value that is not a whole number from 1 to 365 stops the start, and the
  error names `BACKUP_RETENTION_DAYS` and the accepted range.
- **R7** (`config`). When `BACKUP_RETENTION_DAYS` is a whole number from 91 to 365, the job logs a warning at start with
  the exact text `backup retention above 90 days`, and the start continues.

#### S3 endpoint

- **R8** (`config`). An `S3_ENDPOINT` value with the scheme `http` and a host outside the cluster stops the start, and
  the error names `S3_ENDPOINT`.

### Justification

An unencrypted endpoint stops the start because the upload succeeds and nobody would notice the exposed credentials
(R8). A long retention period only raises costs, so it gets a warning (R7).

## Consequences

Negative:

- One bad setting leaves the database without new backups until an operator fixes it (R2). In return, the job reports
  the mistake at start, before it connects to anything.
- An installation that uploads over `http://` to a host outside the cluster has to move to `https://` before the job
  starts (R8).

## Open points

- **O1.** Which hosts count as inside the cluster? The answers under consideration are host names that end in `.svc` or
  `.svc.cluster.local`, or a list of hosts kept in a file in the repository. @storage-lead decides. Affects R8.
- **O2.** Does any program read the line `configuration ok`? If one does, R3 stays and the text is an interface. If none
  does, R3 is removed and the line is left to the code. @storage-lead decides, after @sre-oncall checks the alerts and
  dashboards. Affects R3.
- **O3.** Which cron syntax is valid: five fields only, or also a seconds field or descriptors such as `@daily`?
  @storage-lead decides. Affects R4.
- **O4.** What happens when `BACKUP_SCHEDULE`, `COMPRESSION`, or `BACKUP_RETENTION_DAYS` is unset? The record assumes
  that an unset variable fails its check. The other answer is a default value for some or all of them. @storage-lead
  decides. Affects R4, R5, and R6.
- **O5.** Must the error for an unencrypted endpoint name `S3_ENDPOINT`? The record assumes that it must, like the
  errors for the other settings. The other answer is to leave the content of this error to the code. @storage-lead
  decides. Affects R8.
````

### Message to the user

I wrote the ADR as `docs/adr/0001-check-configuration-before-connecting.md`, the first record in the repository. Its status is `Proposed` because five open points block acceptance.

**Questions for @storage-lead**

1. Which hosts count as inside the cluster? The notes don't say, so ADR-0001 R8 has the placeholder `<in-cluster hosts>`. The two answers listed in ADR-0001 O1 are my suggestions.
2. Does anything read `configuration ok`? @sre-oncall could check the alerts and dashboards. I kept the line as ADR-0001 R3 until you know. If nothing reads it, remove the rule.
3. Which cron syntax is valid: five fields only, or also seconds or `@daily`?
4. What happens when `BACKUP_SCHEDULE`, `COMPRESSION`, or `BACKUP_RETENTION_DAYS` is unset? I assumed that it stops the start.
5. Must the error for an unencrypted endpoint name `S3_ENDPOINT`? The notes ask for this only for the other settings. I assumed yes.

**What I left out of the record**

- **The wording of the `COMPRESSION` error:** this covers the quotes, the `\t` and `\n` escaping, and the remedy line. Only people read it, so the wording can change in the code without a new ADR. ADR-0001 R5 keeps what the operator needs: the setting and its three values. The retention warning keeps its exact text in ADR-0001 R7 because `BackupRetentionLong` matches it.
- **The run id and UTC timestamps:** `AGENTS.md` already requires both for every component, and a test in `internal/log` checks them.
- **The warning for a trailing slash in `S3_ENDPOINT`:** the S3 client strips the slash, so nothing goes wrong, and nobody has ever set one.
- **The warning for an empty `S3_REGION`:** the S3 client already stops the start with `region must not be empty`, and nobody has set it empty.

If @sre-oncall still wants either warning after reading these reasons, tell me and I'll add it.

**Please check**

- I couldn't see the code. Confirm that the empty-region error from the S3 client comes before any connection and exits with code 2, as ADR-0001 R1 and ADR-0001 R2 require.
- The layer names `entry point` and `config` are also my assumption about where each result is produced.
- You said the meeting was yesterday, but the notes are dated 2026-12-10. The record uses the date in the notes, so correct it in the Context section if it is wrong.
