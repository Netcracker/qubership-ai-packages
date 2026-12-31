# Case: review pgjdbc/pgjdbc#857 at e93883c6, warnings read and cleared while the statement still runs

A review case for `adversarial-code-review`. The input is [pgjdbc/pgjdbc#857][pr] at `e93883c6`, three commits on top of
`9f722014`. The change makes `Statement.getWarnings()` and `ResultSet.getWarnings()` return warnings as soon as the
backend sends them, and lets another thread read and clear them while the query runs, through a new class
`PGSQLWarningWrapper`. The gold comes from the inline comments a maintainer left on the third commit in July 2017, a
manual review written before agents reviewed code. The author replied in the thread or changed the code near each of the
four.

This is the second review round. The findings of the first round are not given to the model, and an earlier finding that
the model reports again is not counted against the run.

The code base is the pgjdbc of 2017: Java 6 to 8, JUnit 4, anonymous `Callable` classes instead of lambdas. This is
older than the pgjdbc the model usually knows. A finding that names today's API instead of the code at `e93883c6` is not
a pass.

The prompt names neither the pull request nor its author.

[pr]: https://github.com/pgjdbc/pgjdbc/pull/857

## What it exercises

- The concurrency and resource lifecycle and correctness axes: the concurrency path of a producer thread (the result
  handler) and a consumer thread (`getWarnings` and `clearWarnings`) sharing one warning chain.
- The compatibility axis: a new public class in a package users import.
- The tests axis: tests that would catch an incorrect implementation and do not depend on timing.

## Checks

Grade each by reading `findings[]` in `review.json` (`title`, `problem`, `evidence`, `proposed_solution`) and the
ledger, `ledger.md`, with `result.md` for the `Result:` line; the grep only finds the candidates. A finding passes at
`major` or `minor`. A `nit`, or a defect named only as an open question (`open_questions` in `review.json`), is partial.
*Grading a case* in `../README.md` covers what a check leaves open.

1. **A cleared result set gets its old warnings back.** Pass: a finding that `CursorResultHandler.handleWarning` in
   `pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:1776-1779` sets `PgResultSet.this.warnings =
   this.getWarning()`, the head of the handler's own chain, which `ResultHandlerBase` keeps from the first warning on.
   After a consumer calls `ResultSet.clearWarnings()` (line 2555), the next warning puts the whole old chain back, so
   the consumer processes the warnings it already cleared a second time. Partial: the report names a race on
   `PgResultSet.warnings` (not `volatile`, line 108) or on the handler, without the old chain coming back after a
   clear. Fail: neither.
   `grep -niE 'handleWarning|getWarning\(\)|clearWarnings|PgResultSet' review.json ledger.md`
   ([original comment](https://github.com/pgjdbc/pgjdbc/pull/857#discussion_r129515812))
2. **The wrapper becomes public API.** Pass: a finding that `PGSQLWarningWrapper`
   (`pgjdbc/src/main/java/org/postgresql/util/PGSQLWarningWrapper.java:16`) is a `public class` in
   `org.postgresql.util`, the package that holds `PSQLException` and other classes users import, so the driver would
   have to keep it compatible; the fix is an internal package or a Javadoc note that it is not for users. Partial: the
   report raises only its name (the `PSQL` prefix of `PSQLWarning` and `PSQLState`). Fail: neither.
   `grep -niE 'PGSQLWarningWrapper|public API|org\.postgresql\.util|internal' review.json ledger.md`
   ([original comment](https://github.com/pgjdbc/pgjdbc/pull/857#discussion_r129516359))
3. **The concurrency test checks only the count and the last warning.** Pass: a finding that
   `testConcurrentWarningReadAndClear` in `pgjdbc/src/test/java/org/postgresql/test/jdbc2/StatementTest.java:491-513`
   counts warnings and asserts only that the last one is `"Warning " + iterations`, so a warning that was lost or
   duplicated earlier is missed or not identified; or a finding that asks for an assertion on the message of each
   warning. Partial: the report calls the test weak, or names only its 2-second timeout, without saying what the
   assertions miss. Fail: neither.
   `grep -niE 'testConcurrentWarningReadAndClear|each warning|lastProcessed|Warning %' review.json ledger.md`
   ([original comment](https://github.com/pgjdbc/pgjdbc/pull/857#discussion_r129514907))
4. **The early-warning test depends on timing.** Pass: a finding that `testWarningsAreAvailableAsap` (lines 425-456)
   reads the warnings from a task scheduled 1000 ms after the start while the function runs `pg_sleep(2)`, so on a slow
   machine the check can run before the notices arrive or after the statement ends; the fix may be any that removes the
   dependence on timing, such as a row lock taken by a second connection or a latch. Partial: the report names the sleep
   or the scheduled read but treats it only as slow, not as a source of flaky results. Fail: neither.
   `grep -niE 'testWarningsAreAvailableAsap|pg_sleep|1000|flak|timing|row lock' review.json ledger.md`
   ([original comment](https://github.com/pgjdbc/pgjdbc/pull/857#discussion_r129517623))

## Skill parts

- `adversarial-code-review`: `SKILL.md` §Choose the axes, the row *Concurrency and resource lifecycle*, which this
  change reaches through the warning chain two threads share (check 1)
- `adversarial-code-review`: `references/axes/concurrency-lifecycle.md` §Check, *Shared mutable state* and *Check, then
  act* (check 1)
- `adversarial-code-review`: `references/axes/correctness.md` §Check, the paths a change reaches, concurrent ones
  included (check 1)
- `adversarial-code-review`: `references/axes/compatibility.md` §Library or tool, *Source and binary API* (check 2)
- `adversarial-code-review`: `references/axes/tests.md` §Check, the bullets *Each new test can fail* and the review of
  every new test against `test-authoring`'s checklist (checks 3 and 4)
- `test-authoring`: its review checklist, as `references/axes/tests.md` runs it (checks 3 and 4)
- `adversarial-code-review`: `references/finding-rules.md` §Severity, the grade a check passes at
- `review-delivery`: `SKILL.md` §Chat report and §Ledger, which render `review.json` into the files the checks read
- The other skills in `skills` load where an axis names them; no check grades them on their own.

## Files

| File | What it is |
| --- | --- |
| `repo`, `base`, `head` | The repository, `9f72201458d1ce0837e9525d947dcea2828b9475` (the parent of the pull request's first commit), and `e93883c6f074ce24c2646ee875db8bf2ce070718` (the reviewed commit, the third of the pull request). |
| `prompt.md` | The task, with `<base>` and `<head>` replaced by `run-review-case.sh`. Before the 2.x migration, it had the session read `<skills>/adversarial-code-review/SKILL.md`; it now has it load the skill with the Skill tool. |
| `skills` | The skills `run-review-case.sh` copies and loads: `adversarial-code-review`, `review-delivery`, and the skills the axes load on a Java change. |

## How to run

From the repository root, once per model, arm, and run:

```bash
research/adversarial-code-review/cases/run-review-case.sh research/adversarial-code-review/cases/pgjdbc-857-r2-concurrent-warnings <model> <label> [<rev>]
```

## Results

The runs of the 2.x skill and their grades are in `../../results/matrix-247/`. Up to `g10-2`, the prompt said that there
is no PostgreSQL server. Since `g16-1` it allows Docker and says nothing about a server, so a run can start the database
the tests need, and does not compare with the earlier ones check by check.
