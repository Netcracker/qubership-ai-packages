### File: docs/adr/0001-check-configuration-before-connecting.md

````markdown
# Check the backup job's configuration before it connects, and stop the start on a bad setting

## Status

Proposed

## Context

The backup job dumps a PostgreSQL database every night and uploads the dump to an S3-compatible bucket. Operators
configure it through environment variables, which `internal/config` reads and checks.

### Premises

- **P1** (R7). The Alertmanager rule `BackupRetentionLong` matches the exact text `backup retention above 90 days`.
  @sre-oncall reported this in the meeting of 2026-12-10. If the rule matches another text, R7 still produces its
  warning, but no alert fires.

## Decision

We will check every setting before the backup job connects to anything, stop the start on a bad setting, and log the
result of a check that passes.

### Terms

- **setting**: an environment variable that `internal/config` reads.
- **stops the start**: the process exits before it opens a network connection. `internal/config` meets a rule with this
  outcome by returning an error.
- **valid cron expression**: an expression that conforms to `<cron syntax>`.
- **host outside the cluster**: any host whose name does not end in `<cluster host suffix>`.

### Rules

#### Order and exit code

- **R1** (`config`, `entry point`). The job finishes checking every setting before it opens its first network connection.
- **R2** (`entry point`). When a rule of this record stops the start, the process exits with code 2.

#### Values that stop the start

- **R3** (`config`). A `BACKUP_SCHEDULE` value that is not a valid cron expression stops the start, and the error names
  `BACKUP_SCHEDULE`.
- **R4** (`config`). A `COMPRESSION` value other than `gzip`, `zstd`, or `none` stops the start, and the error names
  `COMPRESSION` and lists the three accepted values.
- **R5** (`config`). A `BACKUP_RETENTION_DAYS` value that is not a whole number from 1 to 365 stops the start, and the
  error names `BACKUP_RETENTION_DAYS` and the accepted range.
- **R6** (`config`). An `S3_ENDPOINT` value that combines the `http` scheme with a host outside the cluster stops the
  start, and the error names `S3_ENDPOINT`.

#### Log records at start

- **R7** (`config`). When `BACKUP_RETENTION_DAYS` is from 91 to 365, the job logs a warning at start with the exact
  message `backup retention above 90 days`.
- **R8** (`entry point`). When every setting passes its checks, the job logs the message `configuration ok` before it
  opens its first network connection.

### Justification

Over plain `http`, the S3 credentials would cross the network in clear text. The upload would still succeed, so nobody
would notice, and a warning would not prevent the exposure (R6).

Retention above 90 days is legitimate but raises storage costs, so the job warns and continues (R7).

## Consequences

Negative:

- A bad setting costs the backup of that night, because the job makes no dump until an operator corrects the setting
  (R3, R4, R5, R6). In return, a job with a bad setting never starts a dump or an upload.

## Open points

- **O1.** Which hosts are inside the cluster? The answers under consideration are names that end in
  `.svc.cluster.local`, names that end in either `.svc` or `.svc.cluster.local`, or another suffix that the cluster
  uses. With any suffix, an IP address and `localhost` count as outside the cluster. @storage-lead decides. Affects R6.
- **O2.** Which cron syntax does `BACKUP_SCHEDULE` accept? The answers under consideration are five fields only, or five
  fields and shorthands such as `@daily`. @storage-lead decides. Affects R3.
- **O3.** Does any program match the text `configuration ok`? If one does, R8 keeps the text. If none does, the exact
  text leaves R8, and @storage-lead decides whether the job still has to log a passed check. @sre-oncall checks the
  alerts and log queries. Affects R8.
- **O4.** Does the error for a refused `S3_ENDPOINT` have to name the setting? R6 assumes that it does, as the errors of
  R3, R4, and R5 do. The other answer leaves the content of that error to the code. @storage-lead decides. Affects R6.
- **O5.** P1 rests on a report from the meeting. @sre-oncall verifies it. The definition of `BackupRetentionLong` in the
  deployed Alertmanager configuration, with the environment named, resolves this point.
````

### Message to the user

I drafted the ADR as `docs/adr/0001-check-configuration-before-connecting.md`, the first record in a new `docs/adr/` directory. It stays `Proposed` until its open points are settled.

**Questions that block acceptance**

For @storage-lead:

1. Which host names count as inside the cluster (ADR-0001 O1)? The notes don't say, so the record has the placeholder `<cluster host suffix>`.
2. Which cron syntax is valid: five fields only, or also shorthands such as `@daily` (ADR-0001 O2)? The record has the placeholder `<cron syntax>`.
3. Should the error for a refused `http://` endpoint name `S3_ENDPOINT` (ADR-0001 O4)? The notes don't say, and I assumed yes.

For @sre-oncall:

1. Does any alert or log query match `configuration ok` (ADR-0001 O3)? I kept the exact text in ADR-0001 R8 until someone checks.
2. Can you point to the definition of `BackupRetentionLong`, to confirm the text it matches (ADR-0001 O5)?

**What I left out of the record**

- **Error wording:** the quotes, the `\t` and `\n` escapes, and the remedy line for `COMPRESSION`. Only people read these lines, so the wording can change in the code without a new decision. The record requires that the error name the setting and the three values.
- **Run id and UTC timestamps:** `AGENTS.md` already requires both for every component, and a test in `internal/log` checks them.
- **Warning for a trailing slash in `S3_ENDPOINT`:** the S3 client strips the slash, and nobody has ever set one, so the warning isn't worth its code and test.
- **Warning for an empty `S3_REGION`:** the S3 client already stops the start with `region must not be empty`, and nobody has set it empty.

If you still want any of these, tell me and I'll add it.

**Please also check**

- **Unset variables:** the rules cover values that are set. The notes don't say whether an unset variable gets a default or stops the start. Do you want a rule for that?
- **Layer names:** I haven't seen the code. `config` stands for `internal/config`, and `entry point` is my name for the code that starts the job and sets the exit code. Please check that the rules are tagged with the right one.
- **Meeting date:** you said the meeting was yesterday, but the notes are dated 2026-12-10. I used the date from the notes in ADR-0001 P1, so correct it there if it's wrong.
