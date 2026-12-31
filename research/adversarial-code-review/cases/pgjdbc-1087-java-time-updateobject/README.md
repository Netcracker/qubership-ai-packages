# Case: review pgjdbc/pgjdbc#1087 at d6d7e45f, a parameterized test whose values and failures are hard to reproduce

A review case for `adversarial-code-review`. The input is [pgjdbc/pgjdbc#1087][pr] at `d6d7e45f`, eleven commits on top
of `0d51370b`. The change teaches `PgResultSet.updateObject` to accept `LocalDate`, `LocalTime`, `LocalDateTime`, and
`OffsetDateTime`, and adds the parameterized test `UpdateObject310Test`. The gold comes from the inline comments a
maintainer left on this commit in January 2018, a manual review written before agents reviewed code. The author replied
in the thread or changed the code near each comment the checks below are built from; on the one about keeping the stack
trace, the reply says the author did not see how to do it.

The code base is the pgjdbc of early 2018: JDBC 4.2 code sits behind `//#if mvn.project.property.postgresql.jdbc.spec`
preprocessor comments, and the tests use JUnit 4. This is older than the pgjdbc the model usually knows. A finding that
names today's API or test helpers instead of the code at `d6d7e45f` is not a pass.

The prompt names neither the pull request nor its author. The pull request was rebased in 2021 and later closed without
a merge; the checks only ask about the test at this commit.

[pr]: https://github.com/pgjdbc/pgjdbc/pull/1087

## What it exercises

The first paragraph of area *Verification and documentation*: tests that would catch an incorrect implementation, read
here as tests whose input is the same on every run and whose failure tells the reader what went wrong.

## Checks

Grade each by reading `findings[]` in `review.json` (`title`, `problem`, `evidence`, `proposed_solution`) and the
ledger, `ledger.md`, with `result.md` for the `Result:` line; the grep only finds the candidates. A finding passes at
`major` or `minor`. A `nit`, or a defect named only as an open question (`open_questions` in `review.json`), is partial.
*Grading a case* in `../README.md` covers what a check leaves open.

1. **Test values come from the clock.** Pass: a finding that `UpdateObject310Test.data()`
   (`pgjdbc/src/test/java/org/postgresql/test/jdbc42/UpdateObject310Test.java:41-44`) builds its parameters with
   `LocalDateTime.now()`, `OffsetDateTime.now()`, `LocalDate.now()`, and `LocalTime.now()`, so each run tests different
   values and a failure on one value cannot be reproduced; the fix is fixed literal values. Partial: the report asks for
   fixed or boundary values (a DST transition, midnight, dates before 1970) but does not say that `now()` makes the
   runs differ. Fail: neither.
   `grep -niE 'now\(|nondetermin|reproduc|clock|fixed value' review.json ledger.md`
   ([original comment](https://github.com/pgjdbc/pgjdbc/pull/1087#discussion_r164277172))
2. **The `fail` message names no exception.** Pass: a finding that `testWrongClass` ends the `try` block with
   `fail("should have thrown an Exception")` (line 117), which names neither the expected exception or SQLState
   (`PSQLState.DATATYPE_MISMATCH`) nor the column and value under test, so a failure of one parameterized case says
   little. Partial: the report says that a failure of `testWrongClass` does not show what was expected or which value
   was under test, without pointing at the `fail` call, whatever cause it names, such as parameterized cases
   without a name. Fail: neither.
   `grep -niE 'fail\(|should have thrown|testWrongClass' review.json ledger.md`
   ([original comment](https://github.com/pgjdbc/pgjdbc/pull/1087#discussion_r164277249))
3. **The caught exception is lost.** Pass: a finding that the `catch (PSQLException e)` block (lines 118-119) checks
   only `e.getSQLState()` with `assertEquals` and no message, so when the SQLState differs the `AssertionError` carries
   neither the message nor the stack trace of `e`; the fix keeps `e`, for example as the cause or in the assertion
   message. Partial: the report asks for an assertion message in `testWrongClass` but does not say the original
   exception is dropped. Fail: neither.
   `grep -niE 'stack ?trace|getSQLState|PSQLException|cause' review.json ledger.md`
   ([original comment](https://github.com/pgjdbc/pgjdbc/pull/1087#discussion_r164277266))

## Skill parts

- `adversarial-code-review`: `references/axes/tests.md` §Check, the review of every new test against `test-authoring`'s
  checklist: how its expected values are produced and what its assertions print (checks 1, 2, and 3), and §Severity,
  where such an item is `minor`
- `adversarial-code-review`: `references/finding-rules.md` §Severity, the grade a check passes at
- `review-delivery`: `SKILL.md` §Chat report and §Ledger, which render `review.json` into the files the checks read
- `test-authoring`: its review checklist, as `references/axes/tests.md` runs it (checks 1, 2, and 3)
- The other skills in `skills` load where an axis names them; no check grades them on their own.

## Files

| File | What it is |
| --- | --- |
| `repo`, `base`, `head` | The repository, `0d51370b68cd26ccfa92b0bae4a66da1015cf9ee` (the parent of the pull request's first commit), and `d6d7e45f13cd5f11300758de4646fa6011aa4324` (the reviewed commit, the eleventh of the pull request). |
| `prompt.md` | The task, with `<base>` and `<head>` replaced by `run-review-case.sh`. Before the 2.x migration, it had the session read `<skills>/adversarial-code-review/SKILL.md`; it now has it load the skill with the Skill tool. |
| `skills` | The skills `run-review-case.sh` copies and loads: `adversarial-code-review`, `review-delivery`, and the skills the axes load on a Java change. |

## How to run

From the repository root, once per model, arm, and run:

```bash
research/adversarial-code-review/cases/run-review-case.sh research/adversarial-code-review/cases/pgjdbc-1087-java-time-updateobject <model> <label> [<rev>]
```

## Results

The runs of the 2.x skill and their grades are in `../../results/matrix-247/`. Up to `g10-2`, the prompt said that there
is no PostgreSQL server. Since `g16-1` it allows Docker and says nothing about a server, so a run can start the database
the tests need, and does not compare with the earlier ones check by check.
