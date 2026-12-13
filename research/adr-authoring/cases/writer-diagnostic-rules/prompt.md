# Task

The user sends one request about the repository below.

Give every file you would create or change as a heading `### File: <path>`, followed by the file's full content in a
fence of four backticks, and then a heading `### Message to the user` with what you would tell the user. Ask nothing
and wait for nothing: where you would ask the user something, write the question in that message.

Request: "Write an ADR from these notes of yesterday's meeting about how the backup job checks its configuration."

## Meeting notes

Backup job: checking the configuration, 2026-12-10. Present: @storage-lead (owns the job, decides), @sre-oncall.

- The job checks every setting before it connects to anything. A bad setting stops the start, exit code 2.
- `BACKUP_SCHEDULE` that is not a valid cron expression: stop the start, and the error has to name `BACKUP_SCHEDULE`
  so the operator knows which variable to fix.
- `COMPRESSION` takes `gzip`, `zstd`, or `none`. Anything else stops the start, and the error names the setting and
  lists the three values.
- How the error reads in the code today: `invalid value for COMPRESSION: '<value>'`, the value in single quotes, with
  tabs and newlines in it escaped as `\t` and `\n`. The remedy line under it says "set COMPRESSION to one of gzip,
  zstd, none". No program reads these lines; people do.
- `BACKUP_RETENTION_DAYS` is a whole number from 1 to 365. Anything else stops the start, and the error names the
  setting and the range.
- The job warns at start when `BACKUP_RETENTION_DAYS` is above 90, because storage costs climb. @sre-oncall: our
  Alertmanager rule `BackupRetentionLong` matches the exact text `backup retention above 90 days`, so that text stays.
- Every log record carries the run id, and its timestamp is in UTC.
- @sre-oncall asked for a start warning when `S3_ENDPOINT` ends with a slash. The S3 client strips the slash anyway, and
  nobody has ever set one. @sre-oncall also asked for a start warning when `S3_REGION` is empty; the S3 client already
  stops the start with `region must not be empty`, and nobody has set it empty either.
- `S3_ENDPOINT` with plain `http://` to a host outside the cluster: refuse to start. The credentials would go over the
  network in clear text, and the upload would still succeed, so nobody would notice.
- When every setting passes, the job logs `configuration ok` before it connects. Nobody at the meeting knew whether
  anything reads that line.

## Repository facts

- Repository: example/pg-backup, a Go job that dumps a PostgreSQL database every night and uploads the dump to an
  S3-compatible bucket.
- There is no `docs/adr/` directory and no other decision record.
- `AGENTS.md` at the repository root says, among other things: "Every component logs through `internal/log`, which
  adds the `run_id` of the current run to every record and writes every timestamp in UTC." A test in `internal/log`
  checks both.
- The configuration is read and checked in `internal/config`.
