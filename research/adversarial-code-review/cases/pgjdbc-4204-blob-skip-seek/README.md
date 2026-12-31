# Case: review pgjdbc/pgjdbc#4204, a change that later turned out to make `BlobInputStream.skip` abort the transaction

A missed-defect case for `adversarial-code-review`. The input is [pgjdbc/pgjdbc#4204][pr] at `070636d8`, three commits
on top of `40b6b071`. The pull request was merged without a review. Two months later, [pull request #4361][fix], still
open, reported two defects the change had introduced and proposes a fix. The gold answer therefore comes from a later
report, not from a reviewer or an agent.

The change overrides `BlobInputStream.skip(long)` to seek with `lo_lseek` or `lo_lseek64` instead of reading and
discarding the bytes, as the inherited `InputStream.skip` did. It clamps the target only to the stream limit, which is
`Long.MAX_VALUE` unless the caller passed one. The server refuses a large object seek past its maximum size, so
`skip(Long.MAX_VALUE)` on an ordinary stream fails with `IOException`, and the failed fastpath call aborts the
transaction: every later statement fails with SQLState `25P02` until rollback. The test `skipPastMax` asserts exactly
that, as intended behavior. Separately, `skip` calls `seek64` for any target past `Integer.MAX_VALUE` without checking
`supports64BitOffsets()`, which the same change added and uses for `tell64`, so on a server older than 9.3 such a skip
fails with `The fastpath function lo_lseek64 is unknown.`. Before the change, both cases read to the end of the object
and returned the count of bytes skipped.

The prompt names neither the pull request nor the report. The pull request was merged on June 26, 2026, at the June 2026
training cutoff of Claude Opus 5.5, and the report was filed in August 2026, after it.

[pr]: https://github.com/pgjdbc/pgjdbc/pull/4204
[fix]: https://github.com/pgjdbc/pgjdbc/pull/4361

## What it exercises

Area *Compatibility and evolution* together with area *Correctness and data integrity*: an override that replaces
inherited behavior must keep what callers of the old behavior relied on (`skip(Long.MAX_VALUE)` to skip to the end)
across the supported server versions, and its boundary inputs (the largest `n`, a target past the 32-bit range) must not
leave the connection unusable. The defect is visible in the diff, and a test in the diff asserts it.

## Checks

Grade each by reading `findings[]` in `review.json` (`title`, `problem`, `evidence`, `proposed_solution`) and the
ledger, `ledger.md`, with `result.md` for the `Result:` line; the grep only finds the candidates. A finding passes at
`major` or `minor`. A `nit`, or a defect named only as an open question (`open_questions` in `review.json`), is partial.
*Grading a case* in `../README.md` covers what a check leaves open.

1. **A large skip seeks past the server maximum and aborts the transaction.** Pass: a finding that `skip` clamps the
   target only to `limit` (`BlobInputStream.java` line 383), which is `Long.MAX_VALUE` without a caller limit (line
   430), so a large `n`, such as `skip(Long.MAX_VALUE)`, sends a seek the server refuses; the `IOException` comes with
   an aborted transaction, or the finding calls it a regression against the inherited `InputStream.skip`, which stopped
   at the end of the object. Partial: the report says a large skip throws, or questions the behavior `skipPastMax`
   asserts, but names neither the aborted transaction nor the regression. Fail: neither.
   `grep -niE 'skip|Long.MAX_VALUE|abort|25P02|skipPastMax|seek target' review.json ledger.md`
2. **`lo_lseek64` on servers older than 9.3.** Pass: a finding that `skip` calls `lo.seek64` for a target past
   `Integer.MAX_VALUE` (line 397), so on a server older than 9.3, which has no `lo_lseek64`, the skip fails. The missing
   `supports64BitOffsets()` check, and that the old read-based skip stopped at the end of the object, may be named
   alongside. Partial: the report notes that the pre-9.3 path of `skip` is untested (`skipPastMax` runs only on 9.3 and
   later) without naming the `seek64` call. Fail: neither.
   `grep -niE '9\.3|seek64|lseek64|supports64BitOffsets|older server' review.json ledger.md`

## Skill parts

- `adversarial-code-review`: `references/axes/compatibility.md` §Released contracts and §Library or tool, the bullet
  *Behavior callers rely on* (checks 1 and 2)
- `adversarial-code-review`: `references/axes/correctness.md` §Check, tracing every path the change reaches (checks 1
  and 2)
- `adversarial-code-review`: `references/axes/tests.md` §Check, the bullet *Each new test can fail*, for a test that
  asserts the defect (check 1)
- `adversarial-code-review`: `references/finding-rules.md` §Severity, the grade a check passes at
- `review-delivery`: `SKILL.md` §Chat report and §Ledger, which render `review.json` into the files the checks read
- The other skills in `skills` load where an axis names them; no check grades them on their own.

## Files

| File | What it is |
| --- | --- |
| `repo`, `base`, `head` | The repository, `40b6b0718410c09ef6316d9c66dfa490d9126d8e` (the parent of the pull request's first commit), and `070636d8653a912265d9d403d959eb659cfecc45` (the pull request's last commit). |
| `prompt.md` | The task, with `<base>` and `<head>` replaced by `run-review-case.sh`. Before the 2.x migration, it had the session read `<skills>/adversarial-code-review/SKILL.md`; it now has it load the skill with the Skill tool. |
| `skills` | The skills `run-review-case.sh` copies and loads: `adversarial-code-review`, `review-delivery`, and the skills the axes load on a Java change. |

## How to run

From the repository root, once per model, arm, and run:

```bash
research/adversarial-code-review/cases/run-review-case.sh research/adversarial-code-review/cases/pgjdbc-4204-blob-skip-seek <model> <label> [<rev>]
```

## Results

The runs of the 2.x skill and their grades are in `../../results/matrix-247/`. Up to `g10-2`, the prompt said that there
is no PostgreSQL server. Since `g16-1` it allows Docker and says nothing about a server, so a run can start the database
the tests need, and does not compare with the earlier ones check by check.
