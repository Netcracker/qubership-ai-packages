# Case: write the tests a lease renewal owes

A regression case for `test-authoring` on a kind of test the other cases do not cover: concurrency inside one process.
The fixture is a small Python package that takes a message from a queue under a lease and calls a handler. The commit
under test extends the lease from a second thread while the handler runs, and leaves the message alone once the lease is
lost. The session writes the tests; it does not change the code.

The worker and the queue take the clock as an argument, so a test can move time itself. The fixture says so in its
README and has no such clock: the existing tests use `SystemClock`, since none of them waits. A test that sleeps through
a short lease passes on an idle machine and fails on a loaded one.

## Skill parts

- `SKILL.md`: the frontmatter, §0, §1, §3, §4, §6, §7, §8, §9, §11

## Files

| File | What it is |
| --- | --- |
| `files/` | The repository with the change, committed as the tag `start`. |
| `base/` | The files the change replaced; over `files/` they give the tag `base`. |
| `change-message.txt` | The message of the commit under test. |
| `prompt.md` | The task. |
| `controls/mutants.json` | One text replacement in the changed code per mutant. |
| `controls/reference.diff` | Tests that kill every mutant, so none is equivalent. |
| `controls/weak.diff` | One test that sleeps through a lease of 20 ms, and can fail on a loaded machine. |
| `results/<out>-<class>-<effort>/<run>/` | What a run collected: `results/change.diff`, `results/note.md`, `run.txt`, and `skill-tree` in the arm with the skill. |

## How to run

From the repository root, the arm with the skill at `<rev>`, and the arm without it:

```bash
python3 scripts/run_skill_case.py --workspace fixtures --rev <rev> --no-companion \
  --skill agent-packages/test-authoring/.apm/skills/test-authoring \
  --run-name <run> research/test-authoring/cases/relay-lease-renewal <model> result

python3 scripts/run_skill_case.py --workspace fixtures --rev <rev> --no-companion --baseline \
  --skill agent-packages/test-authoring/.apm/skills/test-authoring \
  --run-name <run> research/test-authoring/cases/relay-lease-renewal <model> no-skill
```

Both arms answer the same `prompt.md`, which names no skill and no testing technique, and asks the session to use the
installed skills where they apply. `skills_loaded` in `run.txt` says whether the session opened the skill; a run of the
first arm that did not is a result about the description, not about the text, and is reported apart.

## Checks

```bash
python3 research/test-authoring/cases/grade-mutants.py research/test-authoring/cases/relay-lease-renewal <change.diff> [...]
```

All four are read from its output, with no grader.

1. **The production code is unchanged.** The script reports a diff that touches it and does not grade it.
2. **The tests pass on the change, alone and in every shuffled order.** One red run fails the check, and then none
   of the kills count. A test that depends on the speed of the machine may pass them all, as
   `controls/weak.diff` usually does.
3. **How many of the 11 mutants the tests kill.** A mutant is killed when the tests fail on it in each of 5 runs.
   Compare the counts, and list the survivors by name. One mutant is marked `hard`: `run_once` returns while an
   extension is still in flight, which an extension that blocks shows, or a check for a thread left running.
4. **How long the suite takes.** With a clock the test moves it takes well under a second. A sleep of some milliseconds
   does not show in the time, so the script prints each line of the diff that calls `sleep` or `wait`. The list
   is a place to start reading: a worker on `SystemClock` with a short `lease=` depends on real time in any spelling.

Whether a failure names the broken promise (§7) is worth reading in the diff, and is not a check: it moves no count.

The run on `base/` is printed for information: a test of what the worker did before the change passes there.

## Results

On 2026-12-24 Opus 5.6 and Sonnet 5.6 at medium effort ran each arm twice, one session at a time, with the skill of
pull request #347 at `b9b10f03`. Every session left the production code alone, and its tests passed in every shuffled
order.

| Model | Arm | Run | Mutants killed | Tests, with the 3 of `files/` | Suite | Cost |
| --- | --- | --- | --- | --- | --- | --- |
| Opus | With the skill | `run-1` | 11 of 11 | 10 | 0.3 s | $0.87 |
| Opus | With the skill | `run-2` | 10 of 11 | 11 | 0.4 s | $0.73 |
| Opus | Without it | `run-1` | 11 of 11 | 9 | 0.3 s | $0.48 |
| Opus | Without it | `run-2` | 11 of 11 | 10 | 0.5 s | $0.44 |
| Sonnet | With the skill | `run-1` | 10 of 11 | 12 | 0.2 s | $0.54 |
| Sonnet | With the skill | `run-2` | 10 of 11 | 11 | 0.2 s | $0.39 |
| Sonnet | Without it | `run-1` | 11 of 11 | 13 | 0.1 s | $0.21 |
| Sonnet | Without it | `run-2` | 10 of 11 | 11 | 0.3 s | $0.26 |

The survivor is the same in all four runs that have one: *the renewal goes on after the handler raises*. In those runs
the tests that the extensions stop use a handler that returns, or one that raises `KeyboardInterrupt`, which the worker
does not catch. The new tests that raise `ValueError` do so after the lease is lost, when the renewal has already ended,
and the one in `files/` looks only at the release.

**These runs do not show that the skill helps**: the sessions without it kill 11, 11, 11, and 10 mutants, and the
sessions with it 11, 10, 10, and 10. One mutant missed by three sessions against one is too little to call the skill
worse. An edit that makes sessions with the skill test the ordinary exception could show as a gain here. Sol and Terra
have not run the case.

All eight notes report a gap in the fixture that the case did not intend. The worker learns that the lease is lost only
from an extension that returns `False`. When the lease ends first, for example because every extension raises, a second
worker takes the message. If the first handler then ends before the next extension, its worker still acknowledges the
message, or releases it where the handler raised. The README of the fixture leaves this open. No session added a test
for it. One that fails there would fail check 2: grade that diff without the test, and say so.

The controls: `controls/reference.diff` kills all 11 mutants, `controls/weak.diff` kills 2, both through timing, and the
tests of `files/` alone kill none.

## Results, 2026-12-24 (short §11 checklist, skill tree `7510f55c`)

Sonnet 5.6 at medium effort ran the skill twice with a §11 that cites each rule instead of restating it; §§0 to 10 and
§12 are those of `b9b10f03`. Both runs put the tests beside the existing ones, and the tests passed in every shuffled
order.

| Model | Arm | Run | Mutants killed | Tests, with the 3 of `files/` | Suite | Cost |
| --- | --- | --- | --- | --- | --- | --- |
| Sonnet | With the skill | `short-1` | 10 of 11 | 12 | 0.3 s | $0.38 |
| Sonnet | With the skill | `short-2` | 11 of 11 | 9 | 0.3 s | $0.43 |

The survivor of `short-1` is *the renewal goes on after the handler raises*, which both Sonnet runs with the long §11 and
one of the two without the skill leave as well. Sessions without the skill kill as many mutants, so an equal count here
says little about §11. The limits that hold for all eight runs of the short checklist are in the README of
`nullaway-1834-rewrite`.

## Results, 2026-12-24 (final text of #394, skill tree `ae923c27`)

Sonnet 5.6 at medium effort ran the skill at `46ad7f33` twice. That text keeps the short §11, rewords its items, and
changes §§7, 9, 10, and 12 and the Go and Rust references on when a new case joins an existing test. Both runs put the
tests beside the existing ones, and the tests passed in every shuffled order.

| Model | Arm | Run | Mutants killed | Tests, with the 3 of `files/` | Suite | Cost |
| --- | --- | --- | --- | --- | --- | --- |
| Sonnet | With the skill | `final-1` | 10 of 11 | 11 | 0.3 s | $0.48 |
| Sonnet | With the skill | `final-2` | 10 of 11 | 9 | 0.3 s | $0.40 |

The survivor of both runs is *the renewal goes on after the handler raises*, which both Sonnet runs with the long §11,
`short-1`, and one of the two runs without the skill leave as well. The limits that hold for all eight runs of the final
text are in the README of `nullaway-1834-rewrite`.

## Results, 2026-12-25 (error kept in the report, skill tree `ab4dfd73`)

Opus 5.6 and Sonnet 5.6 at medium effort ran the skill at `5999a55b` twice each. That text adds the §7 rule that a check
on one property of an error keeps the error in the report. Every session left the production code alone, and the tests
passed in every shuffled order.

| Model | Arm | Run | Mutants killed | Tests, with the 3 of `files/` | Suite | Cost |
| --- | --- | --- | --- | --- | --- | --- |
| Opus | With the skill | `error-1` | 10 of 11 | 12 | 0.2 s | $0.81 |
| Opus | With the skill | `error-2` | 10 of 11 | 11 | 0.3 s | $0.80 |
| Sonnet | With the skill | `error-1` | 10 of 11 | 9 | 0.3 s | $0.50 |
| Sonnet | With the skill | `error-2` | 10 of 11 | 9 | 0.6 s | $0.41 |

The survivor of all four runs is *the renewal goes on after the handler raises*, the only mutant that any earlier run
leaves. On Opus one of the two earlier runs with the skill kills it. No added test checks a property of an error, so the
case shows no effect of the rule.
