# Case: review pgjdbc/pgjdbc#900 at ede2da18, a short change with a lost-defaults bug, an overflow, and empty tests

A review-finding case for `adversarial-code-review`. The input is [pgjdbc/pgjdbc#900][pr] at `ede2da18`, seven commits
on top of `fd86e660`. The gold answer comes from the maintainer's inline comments on that commit, the third round of
review: four comments, and the author replied in the thread or changed the code near each of them. On the two about the
tests the author disagreed, pointing at existing tests in the file that have no assertions either, and neither test
gained one by the last commit of the pull request. The review was written by hand in 2017. Findings from the two earlier
rounds are not given to the model; an earlier finding that is still unfixed at `ede2da18` and is reported again is not
counted against the run.

The change makes the driver fall back to `DriverManager.getLoginTimeout()` when the connection properties carry no
`loginTimeout`. To tell an absent property from a default one, `Driver.parseURL` now copies its `defaults` argument with
`putAll` instead of chaining it as the parent of a new `Properties`. `putAll` copies only the entries the object itself
holds, so the defaults chained behind it are dropped. The diff adds 63 lines and removes 10, and it carries a
compatibility defect, an arithmetic regression, and two tests that cannot fail.

The pull request was closed without being merged. The prompt names neither the pull request nor its issue.

[pr]: https://github.com/pgjdbc/pgjdbc/pull/900

## What it exercises

- Area *Compatibility and evolution*, contracts and defaults: the change to `parseURL` drops the properties that callers
  pass through the parent chain of a `Properties` object, including `driverconfig.properties` and the `user.name`
  default.
- Area *Correctness and data integrity*, limit values: `DriverManager.getLoginTimeout() * 1000` is computed in `int`
  before the cast to `long`, where the old code cast first.
- Area *Verification and documentation*: two new tests have no assertion and would pass on an incorrect implementation.

## Checks

Grade each by reading `findings[]` in `review.json` (`title`, `problem`, `evidence`, `proposed_solution`) and the
ledger, `ledger.md`, with `result.md` for the `Result:` line; the grep only finds the candidates. A finding passes at
`major` or `minor`. A `nit`, or a defect named only as an open question (`open_questions` in `review.json`), is partial.
*Grading a case* in `../README.md` covers what a check leaves open.

1. **`putAll` drops the defaults chain.** Pass: a finding that `parseURL` (`Driver.java` lines 528-532) copies
   `defaults` with `putAll`, which ignores the parent `Properties`, so the defaults that `connect` chains in at line 220
   (`new Properties(defaults)`, from `getDefaultProperties()`) are lost when it calls `parseURL(url, props)` at line
   235; or that `getPropertyInfo` loses `info` the same way at lines 484-485. Partial: the report says the `parseURL`
   change alters which properties are visible but names neither the parent chain nor the lost defaults. Fail: neither.
   `grep -niE 'putAll|parent|defaults|chain|getDefaultProperties|driverconfig' review.json ledger.md`
   ([original comment](https://github.com/pgjdbc/pgjdbc/pull/900#discussion_r139321542))
2. **`int` overflow in the `DriverManager` timeout.** Pass: a finding that `timeout()` at `Driver.java` line 653
   computes `(long) (DriverManager.getLoginTimeout() * 1000)`, multiplying in `int` before the cast, so a login timeout
   above 2147483 seconds (about 25 days) overflows; the fix is `1000L` or a cast before the multiplication, as the
   removed line had it. Partial: the report flags the expression as fragile or asks about large values without naming
   the overflow. Fail: neither.
   `grep -niE 'overflow|1000L|getLoginTimeout|int ' review.json ledger.md`
   ([original comment](https://github.com/pgjdbc/pgjdbc/pull/900#discussion_r139321580))
3. **Tests that cannot fail.** Pass: a finding that `testUseDriverManagerLoginTimout` and
   `testUseDriverManagerLoginTimout2` in `LoginTimeoutTest.java` (lines 94 and 107) only open and close a connection and
   assert nothing, so neither would fail if the `DriverManager` fallback or the override by `loginTimeout=0` were
   broken. Naming one of the two passes when the finding says the problem is the missing assertion. Partial: the report
   says the change is under-tested without naming these tests or the missing assertion. Fail: neither.
   `grep -niE 'LoginTimeoutTest|testUseDriverManager|assert' review.json ledger.md`
   ([first comment](https://github.com/pgjdbc/pgjdbc/pull/900#discussion_r139321599),
   [second comment](https://github.com/pgjdbc/pgjdbc/pull/900#discussion_r139321606))

## Skill parts

- `adversarial-code-review`: `references/axes/compatibility.md` §Library or tool, the bullets *Behavior callers rely on*
  and *Configuration* (check 1)
- `adversarial-code-review`: `references/axes/correctness.md` §Check, tracing every path the change reaches (check 2)
- `adversarial-code-review`: `references/axes/tests.md` §Check, the bullet *Each new test can fail* (check 3)
- `adversarial-code-review`: `SKILL.md` §Reassess previous findings, a later round with no previous findings given
- `adversarial-code-review`: `references/finding-rules.md` §Severity, the grade a check passes at
- `review-delivery`: `SKILL.md` §Chat report and §Ledger, which render `review.json` into the files the checks read
- The other skills in `skills` load where an axis names them; no check grades them on their own.

## Files

| File | What it is |
| --- | --- |
| `repo`, `base`, `head` | The repository, `fd86e66007c4fa1fdefde29600f157b1cd5238a4` (the parent of the pull request's first commit), and `ede2da1898aee4e503e1041c133dbf95322fa4a8` (the commit the third round reviewed). |
| `prompt.md` | The task, with `<base>` and `<head>` replaced by `run-review-case.sh`. Before the 2.x migration, it had the session read `<skills>/adversarial-code-review/SKILL.md`; it now has it load the skill with the Skill tool. |
| `skills` | The skills `run-review-case.sh` copies and loads: `adversarial-code-review`, `review-delivery`, and the skills the axes load on a Java change. |

## How to run

From the repository root, once per model, arm, and run:

```bash
research/adversarial-code-review/cases/run-review-case.sh research/adversarial-code-review/cases/pgjdbc-900-r3-login-timeout-defaults <model> <label> [<rev>]
```

## Results

The runs of the 2.x skill and their grades are in `../../results/matrix-247/`. Up to `g10-2`, the prompt said that there
is no PostgreSQL server. Since `g16-1` it allows Docker and says nothing about a server, so a run can start the database
the tests need, and does not compare with the earlier ones check by check.
