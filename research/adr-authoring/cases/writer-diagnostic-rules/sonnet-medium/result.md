### File: docs/adr/0001-check-backup-configuration-before-connecting.md

````markdown
# Check every setting of the backup job before it connects, and stop the start on a bad setting

## Status

Proposed

## Context

The backup job dumps a PostgreSQL database every night and uploads the dump to an S3-compatible bucket. `internal/config`
reads and checks its configuration. @storage-lead owns the job and decided the points below with @sre-oncall at the
meeting of 2026-12-10.

Operations depends on the job's start in two ways. The Alertmanager rule `BackupRetentionLong` matches the exact text
`backup retention above 90 days` in the job's logs. A plain `http://` endpoint outside the cluster sends the S3
credentials in clear text, and the upload still succeeds, so nothing signals the problem.

### Goals

- **G1**. An operator who sees a start failure can tell which setting to fix.
- **G2**. A setting that would send credentials in clear text over the network never goes unnoticed.

## Decision

We will check every setting of the backup job before it connects to any other system, and stop the start on a bad
setting with an error that names the setting.

### Terms

- **stops the start**: the process exits with code 2 before it connects to any other system, such as the database or S3.
  A function that checks settings meets it by returning an error that the entry point turns into that exit.
- **external host**: any host other than one that satisfies `<in-cluster host test>`. O1 asks for the test.
- **valid cron expression**: an expression in `<cron dialect>`. O3 asks for the dialect.

### Rules

#### When settings are checked

- **R1** (`config`). The job checks every setting it reads before it connects to any other system.

#### Values that stop the start

- **R2** (`config`). A `BACKUP_SCHEDULE` that is not a valid cron expression stops the start, and the error names
  `BACKUP_SCHEDULE`.
- **R3** (`config`). A `COMPRESSION` other than `gzip`, `zstd`, or `none` stops the start, and the error names
  `COMPRESSION` and lists `gzip`, `zstd`, and `none`.
- **R4** (`config`). A `BACKUP_RETENTION_DAYS` that is not a whole number from 1 to 365 inclusive stops the start, and
  the error names `BACKUP_RETENTION_DAYS` and the range 1 to 365.
- **R5** (`config`). An `S3_ENDPOINT` with the scheme `http` and an external host stops the start.

#### What the job logs

- **R6** (`config`). When `BACKUP_RETENTION_DAYS` is above 90, the job logs a warning at start whose text is
  `backup retention above 90 days`.
- **R7** (`config`). When every setting passes the checks of R2 to R5, the job logs `configuration ok` before it
  connects to any other system.

### Implementation notes

Adds no requirement. Table-driven tests in `internal/config` can cover each case of R2 to R6: one valid value, and one
value for each way the setting can fail.

### Justification

The job checks everything before it connects (R1), so a bad setting never leaves a half-started run with a connection
already open. Each error names the setting at fault, and lists the accepted values or range where they form a set, so
the operator knows what to fix (R2, R3, R4, G1).

Retention above 90 days is valid but costs storage, so it warns and does not stop the start. The warning text is fixed
because `BackupRetentionLong` matches it (R6).

A plain `http://` endpoint outside the cluster is refused, not warned about (R5, G2). The upload would succeed over
that connection, so a warning in a log would be the only sign, and nobody reads it.

### Alternatives considered

- **A1. Log a warning for an `http://` `S3_ENDPOINT` with an external host and continue.** Rejected by R5: the upload
  succeeds, so nothing else would show the problem (G2).

## Consequences

Negative:

- A deployment that points `S3_ENDPOINT` at a plain `http://` host outside the cluster cannot start (R5). In return,
  credentials never cross the network in clear text (G2).
- The warning text is fixed by an external alert rule (R6). Changing it requires changing `BackupRetentionLong` too.

## Open points

- **O1.** What counts as a host inside the cluster for R5? @storage-lead decides. Answers under consideration: a host
  name that ends in `.svc` or `.svc.cluster.local`, or a named set of hosts kept in one file of the repository. Affects
  R5 and the term **external host**.
- **O2.** Does anything read the line `configuration ok`? @sre-oncall will check alerts and dashboards, and @storage-lead
  decides. If something reads it, R7 stays as written. If nothing does, R7 can drop the fixed text and require only a
  log record that reports the passed check, or be removed. Affects R7.
- **O3.** Which cron dialect is valid for `BACKUP_SCHEDULE`? @storage-lead decides. Answers under consideration: the
  standard five-field form, or the five-field form with an optional seconds field. This record assumes the form that
  the cron parser of the job accepts today. Affects R2 and the term **valid cron expression**.
````

### Message to the user

I wrote the ADR as `docs/adr/0001-check-backup-configuration-before-connecting.md`. It is `Proposed`, because three open points block acceptance.

**Questions for @storage-lead and @sre-oncall**
- **O1:** How do we tell a host inside the cluster from an external one? R5 refuses plain `http://` to an external host, and the notes don't say what "outside the cluster" means. I left a visible placeholder in the record.
- **O2:** Does anything read `configuration ok`? Until someone answers, R7 keeps the exact text.
- **O3:** Which cron dialect counts as valid for `BACKUP_SCHEDULE`?

**Left out of the rules**
- **Wording of the `COMPRESSION` error:** the quoting, the escaping of tabs and newlines, and the remedy line are not in the record. No program reads them, so the record only requires that the error names the setting and lists `gzip`, `zstd`, and `none`. If you want the wording fixed, say so and I will add it as a rule.
- **`run_id` and UTC timestamps:** `AGENTS.md` and the test in `internal/log` already cover them for every component.
- **The two `S3_ENDPOINT` and `S3_REGION` start warnings:**
  - A trailing slash on `S3_ENDPOINT` is stripped by the S3 client, and nobody sets one.
  - An empty `S3_REGION` already stops the start in the S3 client, and nobody sets it empty.
  - Neither failure would go unnoticed, so a rule would cost more than it protects. If @sre-oncall still wants them, I will write them as decisions.

**Not included**
- **No Owner or Participants and approvers headings:** there are no earlier records, and `AGENTS.md` as quoted doesn't ask for them. @storage-lead is named in Context as the decider.
- **No `Date` heading:** it is added when the record is accepted.
- **No reading guide or trailers:** adding a guide commits the team to ending every commit message and pull request description for governed code with `Implements` and `Defers` trailers. I did not add one. Tell me if you want it.
- **No Confirmation section:** I don't know of any existing tests for these rules.
- **Not checked against code:** there was no checkout, so I did not check whether `internal/config` already meets these rules.
