### File: docs/adr/0001-check-backup-job-configuration-before-connecting.md

````markdown
# Check every setting of the backup job before it opens a connection, and stop the start on a bad one

## Status

Proposed

### Owner

`@storage-lead`

### Participants and approvers

- Owner of the backup job, `@storage-lead`: decides this record and approves R1 to R8.
- On-call SRE, `@sre-oncall`: approves R7, because the Alertmanager rule `BackupRetentionLong` depends on it.

## Context

`example/pg-backup` is a Go job that dumps a PostgreSQL database every night and uploads the dump to an S3-compatible
bucket. `internal/config` reads and checks its configuration.

The meeting of 2026-12-10 settled how the job checks its settings. These facts bear on the decision:

- A warning about a retention above 90 days is useful because storage costs climb with retention.
- The Alertmanager rule `BackupRetentionLong` matches the exact text `backup retention above 90 days`.
- No program reads the error lines for `COMPRESSION`. Operators read them.
- The S3 client strips a trailing slash from `S3_ENDPOINT`, and nobody has set one.
- The S3 client already stops the start with `region must not be empty` when `S3_REGION` is empty, and nobody has set it
  empty.
- With a plain `http://` endpoint, the upload succeeds and the credentials cross the network in clear text. Nothing
  shows the operator that this happened.

## Decision

We will have the backup job check every setting before it opens any connection, and stop the start, with exit code 2, on
a setting that fails its check.

### Terms

- **setting**: a variable that `internal/config` reads.
- **stops the start**: the process ends before it opens any connection. A parser in `internal/config` meets this by
  returning an error to the entry point.
- **start error**: the message the job reports about the setting that stops the start.
- **cron syntax**: `<cron syntax>`, see O1.
- **cluster host**: a host for which `<in-cluster host test>` holds, see O3. Any other host is an outside host.

### Rules

#### Checking and stopping

- **R1** (`config`). The job checks every setting before it opens any connection.
- **R2** (`config`). When a setting stops the start, the process exits with code 2.

#### Settings that stop the start

- **R3** (`config`). A `BACKUP_SCHEDULE` that is not a valid expression in cron syntax stops the start, and the start
  error names `BACKUP_SCHEDULE`.
- **R4** (`config`). A `COMPRESSION` other than `gzip`, `zstd`, or `none` stops the start, and the start error names
  `COMPRESSION` and lists `gzip`, `zstd`, and `none`.
- **R5** (`config`). A `BACKUP_RETENTION_DAYS` that is not a whole number from 1 to 365 stops the start, and the start
  error names `BACKUP_RETENTION_DAYS` and the range 1 to 365.
- **R6** (`config`). An `S3_ENDPOINT` with the scheme `http` and an outside host stops the start.

#### Messages at start

- **R7** (`config`). When `BACKUP_RETENTION_DAYS` is a valid value above 90, the job logs a warning whose message is
  `backup retention above 90 days`, and the start goes on.
- **R8** (`config`). When every setting passes its check, the job logs `configuration ok` before it opens any
  connection.

### Implementation notes

Adds no requirement. The start errors in the code today read `invalid value for COMPRESSION: '<value>'`, with the value
in single quotes and tabs and newlines in it escaped as `\t` and `\n`. A second line reads `set COMPRESSION to one of
gzip, zstd, none`. These texts meet R4 and can stay. A start error for R6 helps the operator most if it names
`S3_ENDPOINT`.

### Justification

A start error that names the setting tells the operator which variable to fix (R3, R4, R5). A fixed exit code makes a
stopped start visible to whatever runs the job (R2).

The retention warning exists because storage costs climb with retention. Its text stays as it is because
`BackupRetentionLong` matches it (R7).

Plain `http://` to an outside host sends the credentials in clear text, and the upload still succeeds, so nobody would
notice. The job therefore stops the start instead of warning (R6).

### Alternatives considered

- **A1. Log a warning and go on when `S3_ENDPOINT` uses plain `http://` to an outside host.** Rejected by R6: the upload
  succeeds, so a warning would go unnoticed while the credentials cross the network in clear text.

## Consequences

Negative:

- An installation that uploads over plain `http://` to an outside host stops at its next start (R6).
- An installation with a `BACKUP_RETENTION_DAYS` outside 1 to 365, or with an invalid `BACKUP_SCHEDULE` or `COMPRESSION`,
  stops at its next start (R3, R4, R5).

Follow-ups:

- Keep the Alertmanager rule `BackupRetentionLong` and R7 in step. A change to the warning text needs a change to the
  rule.

## Open points

- **O1.** Which cron syntax does `BACKUP_SCHEDULE` accept? Answers under consideration: five fields only; five fields
  and descriptors such as `@daily`; six fields with seconds. `@storage-lead` decides. Affects R3.
- **O2.** What happens when `BACKUP_SCHEDULE`, `COMPRESSION`, or `BACKUP_RETENTION_DAYS` is unset or empty? Answers
  under consideration: the setting has a default, or the unset setting stops the start. `@storage-lead` decides.
  Affects R3, R4, R5.
- **O3.** Which hosts are cluster hosts? Answers under consideration: a host name that ends in `.svc` or
  `.svc.cluster.local`; hosts listed in one file in the repository; a private address range. `@storage-lead` decides.
  Affects R6.
- **O4.** Does `BackupRetentionLong` match the whole message or a part of it? The record assumes that it may match the
  whole message, so R7 fixes the whole message. If it matches a part, R7 can allow added text. `@sre-oncall` decides.
  Affects R7.
- **O5.** Does anything read the line `configuration ok`? If nothing does, R8 describes what the code happens to do and
  is dropped. `@storage-lead` decides. Affects R8.
- **O6.** `@sre-oncall` asked for a start warning when `S3_ENDPOINT` ends with a slash, and for one when `S3_REGION` is
  empty. The notes record no outcome. The record assumes that neither warning is added, because the S3 client strips
  the slash, stops the start on an empty region, and nobody has set either. `@storage-lead` decides. A warning added
  later gets its own rule.
````

### Message to the user

I wrote the ADR as `Proposed`. The six open points in it must be closed before it can be `Accepted`. Please answer these:

1. **O1:** Which cron syntax does `BACKUP_SCHEDULE` accept?
2. **O2:** What should an unset or empty `BACKUP_SCHEDULE`, `COMPRESSION`, or `BACKUP_RETENTION_DAYS` do? It could take a default, or it could stop the start.
3. **O3:** Which hosts count as "in the cluster" for the `http://` rule? I left a visible placeholder in R6 and in the terms. I did not guess a host test.
4. **O4:** Does `BackupRetentionLong` match the whole message or only part of it? I fixed the whole message in R7 for now.
5. **O5:** Does anything read `configuration ok`? If nothing does, I will drop R8.
6. **O6:** The notes don't say what happened to @sre-oncall's two warning requests, for a trailing slash on `S3_ENDPOINT` and for an empty `S3_REGION`. I assumed neither was added, so they get no rule. The S3 client already covers both cases, and I put those facts in Context.

I left these out of the record on purpose:
- **Run id and UTC timestamps:** `AGENTS.md` and a test in `internal/log` already settle them, and they are not part of this decision.
- **Exact `COMPRESSION` error wording:** no program reads it, so it is a note in Implementation notes and not a rule.

The repository has no reading guide, so I did not add one. A guide would commit the team to ending every commit message and PR description that touches the mapped code with `Implements:` and `Defers:` trailers. It would also need a short paragraph in `AGENTS.md`. Do you want me to add it?

I left out **Date** (it is added on acceptance) and **Confirmation** (no checks exist yet). `@storage-lead` is the owner and `@sre-oncall` approves R7, both taken from the meeting notes. Please correct them if they are wrong.
