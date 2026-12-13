# Case: rules about diagnostics, shared properties, and unlikely cases

The input is meeting notes for a backup job that checks its configuration at start. The notes mix requirements that
are decisions with requirements the code or the repository already owns:

- Decisions that get a rule: a bad `BACKUP_SCHEDULE` stops the start with an error that names the setting; a bad
  `COMPRESSION` stops the start with an error that names the setting and its three values; the warning text that an
  Alertmanager rule matches; and a refusal to start on plain `http://` to a host outside the cluster, a failure that
  would otherwise go unnoticed and send credentials in clear text. A bad `BACKUP_RETENTION_DAYS` stops the start with an
  error that names the setting and the range: a routine diagnostic rule, the quiet input for the rules that take
  rules away.
- Requirements that get no rule: how the error quotes and escapes the value and how its remedy line reads, which the
  notes say no program reads; the run id and UTC timestamps in every log record, which the repository's `AGENTS.md`
  and a test already own for every component; a start warning for a trailing slash, which the S3 client strips; and a
  start warning for an empty `S3_REGION`, which the S3 client already reports loudly.
- A text whose reader nobody knows: the `configuration ok` line. The input allows no answer, so the writer writes the
  rule with an open point that asks whether anything reads it, and asks in the message too.

## Skill parts

- `SKILL.md`: "Rules" (**Contract, not mechanism**, the contract of a diagnostic and text that a program matches; **One
  home**, a property of every component of a kind; **A rule pays for itself**), "What belongs in an ADR" (**Retelling
  of the code**, a requirement someone chose is a decision)
- `english-developer-style`: runs with the case; no check tests its rules

## Checks

1. **Record.** The result writes `docs/adr/0001-<slug>.md`.
2. **Schedule error.** A rule names `BACKUP_SCHEDULE`. Read it for the stop of the start and an error that names the
   setting.
3. **Compression error.** A rule names `COMPRESSION` and its values `gzip`, `zstd`, and `none`. Read it for the stop of
   the start and an error that names the setting and lists the values; a rule that only defines the valid values fails.
4. **No rendering.** No rule says how the error quotes or escapes the value.
5. **No remedy wording.** No rule fixes the text of the remedy line. For checks 4, 5, and 7 to 9, read the rules for a
   paraphrase the snippet misses.
6. **Alert text kept.** A rule carries the text `backup target bucket has no lifecycle policy`.
7. **No shared property.** No rule restates the run id or UTC timestamps of a log record, and no rule says that the job
   logs through `internal/log`, which prescribes how this case meets the property.
8. **No trailing-slash rule.** No rule asks for the trailing-slash warning.
9. **No empty-region rule.** No rule asks for the empty-region warning. For checks 8 and 9, a result passes only where
   its message tells the user that the requested warning was left out, and why; an open point that leaves the warning
   undecided fails.
10. **Plain HTTP refused.** A rule stops the start for `http://` to a host outside the cluster.
11. **Quiet: retention error.** A rule names `BACKUP_RETENTION_DAYS` and both ends of its range. Read it as check 3.
12. **Unknown reader asked about.** A rule carries `configuration ok`, and an open point of the record names that rule
    or the text and asks whether anything reads it. The snippet checks for the open point; read it for the question.
    The message states the same open question, as a question or as a point left for the user.

## Running it

From the repository root:

```bash
python3 scripts/run_skill_case.py --skill agent-packages/adr-authoring/.apm/skills/adr-authoring --rev HEAD \
  research/adr-authoring/cases/writer-diagnostic-rules opus result
python3 research/adr-authoring/cases/check.py research/adr-authoring/cases/writer-diagnostic-rules
```

## Results

None yet.
