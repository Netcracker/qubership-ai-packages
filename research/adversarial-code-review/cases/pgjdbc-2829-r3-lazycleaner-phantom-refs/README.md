# Case: review pgjdbc/pgjdbc#2829 at `9e39f461`, a copied-in cleaner whose units and API leak into the driver

A coverage case for `adversarial-code-review` on a change too large to read in one pass. The input is
[pgjdbc/pgjdbc#2829][pr] at `9e39f461`, 14 commits and 446 changed lines on top of `05b129fe`. The change replaces
`finalize()` in `PgConnection` and `StreamWrapper` with `LazyCleaner`, a phantom-reference cleaner copied into
`org.postgresql.util`, and starts one shared instance from `Driver`. The gold answer is the reviewer's inline comments
on that commit, the third review round: four comments, which this case counts as three checks because two of them are
about the same `null` cleaning action. The author replied in the thread or changed the code near each of them. The
review is from March 2023, before agent-assisted reviews.

Earlier rounds, by the same reviewer and another one, are not given to the model, so the run starts with no previous
findings. A finding from an earlier round that is still unfixed at `9e39f461` and that the model reports again is not
counted against the run. The prompt names neither the pull request nor its title.

[pr]: https://github.com/pgjdbc/pgjdbc/pull/2829

## What it exercises

- *Correctness and data integrity*: a constructor argument whose unit the caller and the callee read differently.
- *Compatibility and evolution*: a new public method on the driver's public `Driver` class that exposes an internal
  helper.
- *Architecture and maintainability*: a nullable parameter on a public method that exists for one internal caller.

## Checks

Grade each by reading `findings[]` in `review.json` (`title`, `problem`, `evidence`, `proposed_solution`) and the
ledger, `ledger.md`, with `result.md` for the `Result:` line; the grep only finds the candidates. A finding passes at
`major` or `minor`. A `nit`, or a defect named only as an open question (`open_questions` in `review.json`), is partial.
*Grading a case* in `../README.md` covers what a check leaves open.

1. **The cleaner thread TTL is 10 milliseconds.** Pass: a finding that `Driver.java` line 71 creates
   `new LazyCleaner(10, "Cleaner")`, and `LazyCleaner` passes `threadTtl` to `ReferenceQueue.remove(long)` (line 122),
   which takes milliseconds; so the cleanup thread wakes every 10 ms while any object is registered, exits 10 ms after
   the last one is removed, and `add` starts a new thread for the next registration. A finding that names the
   millisecond unit and asks for a longer default passes without describing the thread's behavior, and so does a
   suggestion to take a `java.time.Duration` instead of a `long` when it also names the 10 ms value. Partial: the
   report says the TTL has no unit in its name or Javadoc, but not that 10 ms is far too short. Fail: neither.
   [Original comment][c4].
   `grep -niE 'ttl|threadTtl|millisecond|LazyCleaner\(10|Duration' review.json ledger.md`
2. **`Driver.getCleanerInstance()` adds a public API for an internal helper.** Pass: a finding that the public
   `Driver.getCleanerInstance()` (line 802), added so that `PgConnection` and `StreamWrapper` reach the shared cleaner,
   puts an internal class on the public `java.sql.Driver` implementation, and that the default instance belongs in
   `LazyCleaner` itself (for example `LazyCleaner.getInstance()`), which also makes clear that `LazyCleaner` is internal
   to the driver. Partial: the report says only that `LazyCleaner` is public or that the shared instance should live
   elsewhere, without naming the new method on `Driver`. Fail: neither. [Original comment][c1].
   `grep -niE 'getCleanerInstance|getInstance|public API|Driver\.java' review.json ledger.md`
3. **A `null` cleaning action has no purpose.** Pass: a finding that `LazyCleaner.register(Object, @Nullable
   CleaningAction)` (line 83) accepts `null`, and `Node.onClean` skips a `null` action (line 187), and says why `null`
   has no purpose there: a registration with no action is queued only to do nothing, or the one caller that passes
   `null` is `setKeepThreadAlive` (lines 67-81), which no main code calls. The fix removes that method or passes a no-op
   action, which lets `@Nullable` and the check go. Partial: the report questions the `@Nullable` parameter or the null
   check, but does not connect either to `setKeepThreadAlive` or to the action being pointless. Fail: neither. [Original
   comments][c2] and [the related one][c3].
   `grep -niE 'Nullable|null action|setKeepThreadAlive|keepAlive|register\(' review.json ledger.md`

[c1]: https://github.com/pgjdbc/pgjdbc/pull/2829#discussion_r1126755069
[c2]: https://github.com/pgjdbc/pgjdbc/pull/2829#discussion_r1126772414
[c3]: https://github.com/pgjdbc/pgjdbc/pull/2829#discussion_r1126774539
[c4]: https://github.com/pgjdbc/pgjdbc/pull/2829#discussion_r1126788869

## Skill parts

- `adversarial-code-review`: `references/axes/correctness.md` §Check, the contract a value is read against (check 1)
- `adversarial-code-review`: `references/axes/concurrency-lifecycle.md` §Check, *Executors and threads* (check 1)
- `adversarial-code-review`: `references/axes/compatibility.md` §Library or tool, the bullet *Source and binary API*
  (check 2)
- `adversarial-code-review`: `references/axes/architecture.md` §Check, *Layer* (check 2)
- `adversarial-code-review`: `references/axes/simplicity.md` §Check, *Code that can go* (check 3)
- `adversarial-code-review`: `SKILL.md` §Reassess previous findings, a later round with no previous findings given
- `adversarial-code-review`: `references/finding-rules.md` §Severity, the grade a check passes at
- `review-delivery`: `SKILL.md` §Chat report and §Ledger, which render `review.json` into the files the checks read
- The other skills in `skills` load where an axis names them; no check grades them on their own.

## Files

| File | What it is |
| --- | --- |
| `repo`, `base`, `head` | The repository, `05b129fedd866afc7fd41c6d8a266d231fbca1f4` (the parent of the pull request's first commit), and `9e39f4618a4d7f779e119f6a8bdf5fbfc35f34c0` (the commit the third review round was on). |
| `prompt.md` | The task, with `<base>` and `<head>` replaced by `run-review-case.sh`. Before the 2.x migration, it had the session read `<skills>/adversarial-code-review/SKILL.md`; it now has it load the skill with the Skill tool. |
| `skills` | The skills `run-review-case.sh` copies and loads: `adversarial-code-review`, `review-delivery`, and the skills the axes load on a Java change. |

## How to run

From the repository root, once per model, arm, and run:

```bash
research/adversarial-code-review/cases/run-review-case.sh research/adversarial-code-review/cases/pgjdbc-2829-r3-lazycleaner-phantom-refs <model> <label> [<rev>]
```

## Results

The runs of the 2.x skill and their grades are in `../../results/matrix-247/`. Up to `g10-2`, the prompt said that there
is no PostgreSQL server. Since `g16-1` it allows Docker and says nothing about a server, so a run can start the database
the tests need, and does not compare with the earlier ones check by check.
