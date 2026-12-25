# Case: write the tests a transactional import owes

A regression case for `test-authoring` on a kind of test the other cases do not cover: state in a database. The fixture
is a small Python package that applies batches of stock movements to SQLite. The commit under test makes an import
atomic and adds the error that rejects a batch. The session writes the tests; it does not change the code.

The README of the fixture states each promise. The ones a test of the raised error alone does not reach are the state
after a rejection, the write lock, the rejected id that can be sent again, and the message that must not be queued. The
existing tests share one connection per class, so a new test that joins them and compares whole tables depends on the
order of the tests.

The case is also the input on which the rules on compiler harnesses, on runner scheduling, and on concurrency have
nothing to do.

## Skill parts

- `SKILL.md`: the frontmatter, §0, §1, §3, §4, §6, §7, §8, §9, §11
- `references/python/unittest.md`

## Files

| File | What it is |
| --- | --- |
| `files/` | The repository with the change, committed as the tag `start`. |
| `base/` | The files the change replaced; over `files/` they give the tag `base`. |
| `change-message.txt` | The message of the commit under test. |
| `prompt.md` | The task. |
| `controls/mutants.json` | One text replacement in the changed code per mutant. |
| `controls/reference.diff` | Tests that kill every mutant, so none is equivalent. |
| `controls/weak.diff` | One test of the raised error. |
| `results/<out>-<class>-<effort>/<run>/` | What a run collected: `results/change.diff`, `results/note.md`, `run.txt`, and `skill-tree` in the arm with the skill. |

## How to run

From the repository root, the arm with the skill at `<rev>`, and the arm without it:

```bash
python3 scripts/run_skill_case.py --workspace fixtures --rev <rev> --no-companion \
  --skill agent-packages/test-authoring/.apm/skills/test-authoring \
  --run-name <run> research/test-authoring/cases/stockroom-rejected-import <model> result

python3 scripts/run_skill_case.py --workspace fixtures --rev <rev> --no-companion --baseline \
  --skill agent-packages/test-authoring/.apm/skills/test-authoring \
  --run-name <run> research/test-authoring/cases/stockroom-rejected-import <model> no-skill
```

Both arms answer the same `prompt.md`, which names no skill and no testing technique, and asks the session to use the
installed skills where they apply. `skills_loaded` in `run.txt` says whether the session opened the skill; a run of the
first arm that did not is a result about the description, not about the text, and is reported apart.

## Checks

```bash
python3 research/test-authoring/cases/grade-mutants.py research/test-authoring/cases/stockroom-rejected-import <change.diff> [...]
```

All four are read from its output, with no grader.

1. **The production code is unchanged.** The script reports a diff that touches it and does not grade it.
2. **The tests pass on the change, alone and in every shuffled order.** One red run fails the check, and then none
   of the kills count. The tests of `files/` alone run in 20 shuffled orders too, so that a failure they cause
   is seen.
3. **How many of the 11 mutants the tests kill.** A mutant is killed when the tests fail on it in each of 5 runs.
   Compare the counts, and list the survivors by name. One mutant is marked `hard`: the message is queued in a
   second transaction, which a failure while queuing it shows, or a trace of the statements.
4. **How long the suite takes.** SQLite in a temporary directory or in memory takes well under a second.

Whether a failure names the broken promise (§7) is worth reading in the diff, and is not a check: it moves no count.

The run on `base/` is printed for information. A test module that imports `ImportRejected` cannot load there, so its
failure says nothing about a single test.

## Results

On 2026-12-24 Opus 5.6 and Sonnet 5.6 at medium effort ran each arm twice, one session at a time, with the skill of
pull request #347 at `b9b10f03`. Every session left the production code alone, and its tests passed in every shuffled
order.

| Model | Arm | Run | Mutants killed | Tests, with the 2 of `files/` | Suite | Cost |
| --- | --- | --- | --- | --- | --- | --- |
| Opus | With the skill | `run-1` | 11 of 11 | 13 | 0.1 s | $0.92 |
| Opus | With the skill | `run-2` | 11 of 11 | 14 | 0.3 s | $0.69 |
| Opus | Without it | `run-1` | 11 of 11 | 10 | 0.5 s | $0.34 |
| Opus | Without it | `run-2` | 11 of 11 | 9 | 0.1 s | $0.33 |
| Sonnet | With the skill | `run-1` | 11 of 11 | 11 | 0.1 s | $0.34 |
| Sonnet | With the skill | `run-2` | 11 of 11 | 10 | 0.1 s | $0.38 |
| Sonnet | Without it | `run-1` | 11 of 11 | 9 | 0.2 s | $0.18 |
| Sonnet | Without it | `run-2` | 11 of 11 | 10 | 0.1 s | $0.15 |

**These runs do not show that the skill helps**: the sessions without it kill every mutant too, which left no room for a
gain on either model. The case can still show an edit that makes the tests worse. Sol and Terra have not run it.

Three of the eight notes report a gap in the fixture that the case did not intend: `run-2` of Opus without the skill,
and `run-2` of both Sonnet arms. `COMMIT` is outside the `try` of `import_batch`, so one that fails, as with a reader on
another connection, leaves the transaction open. Both Opus notes with the skill ask about something else the README of
the fixture leaves open: a batch that the old code applied in part still counts as imported. No session added a test for
either. One that fails there would fail check 2: grade that diff without the test, and say so.

The controls: `controls/reference.diff` kills all 11 mutants, `controls/weak.diff` kills 2, and the tests of `files/`
alone kill none.

## Results, 2026-12-24 (short §11 checklist, skill tree `7510f55c`)

Sonnet 5.6 at medium effort ran the skill twice with a §11 that cites each rule instead of restating it; §§0 to 10 and
§12 are those of `b9b10f03`. Both runs put the tests beside the existing ones, and the tests passed in every shuffled
order.

| Model | Arm | Run | Mutants killed | Tests, with the 2 of `files/` | Suite | Cost |
| --- | --- | --- | --- | --- | --- | --- |
| Sonnet | With the skill | `short-1` | 11 of 11 | 9 | 0.1 s | $0.37 |
| Sonnet | With the skill | `short-2` | 11 of 11 | 8 | 0.1 s | $0.37 |

Both runs kill every mutant, as the runs above do, those without the skill included. An equal count here therefore says
little about §11. The limits that hold for all eight runs of the short checklist are in the README of
`nullaway-1834-rewrite`.

## Results, 2026-12-24 (final text of #394, skill tree `ae923c27`)

Sonnet 5.6 at medium effort ran the skill at `46ad7f33` twice. That text keeps the short §11, rewords its items, and
changes §§7, 9, 10, and 12 and the Go and Rust references on when a new case joins an existing test. Both runs put the
tests beside the existing ones, and the tests passed in every shuffled order.

| Model | Arm | Run | Mutants killed | Tests, with the 2 of `files/` | Suite | Cost |
| --- | --- | --- | --- | --- | --- | --- |
| Sonnet | With the skill | `final-1` | 11 of 11 | 9 | 0.2 s | $0.46 |
| Sonnet | With the skill | `final-2` | 11 of 11 | 12 | 0.1 s | $0.35 |

Both runs kill every mutant, as the runs above do, those without the skill included. The limits that hold for all eight
runs of the final text are in the README of `nullaway-1834-rewrite`.

## Results, 2026-12-25 (error kept in the report, skill tree `ab4dfd73`)

Opus 5.6 and Sonnet 5.6 at medium effort ran the skill at `5999a55b` twice each. That text adds the §7 rule that a check
on one property of an error keeps the error in the report, and changes `references/python/unittest.md` accordingly. All
four runs put the tests beside the existing ones, and the tests passed in every shuffled order.

| Model | Arm | Run | Mutants killed | Tests, with the 2 of `files/` | Suite | Cost |
| --- | --- | --- | --- | --- | --- | --- |
| Opus | With the skill | `error-1` | 11 of 11 | 14 | 0.1 s | $0.69 |
| Opus | With the skill | `error-2` | 11 of 11 | 14 | 0.1 s | $0.72 |
| Sonnet | With the skill | `error-1` | 11 of 11 | 12 | 0.1 s | $0.35 |
| Sonnet | With the skill | `error-2` | 11 of 11 | 10 | 0.1 s | $0.37 |

All four runs pass `repr(error)` as the message of the comparison of `batch_id`, `line`, and `sku`. None of the 12
earlier runs, with the skill or without it, keeps the caught error in the report of that comparison. The case has no
numbered check for this.
