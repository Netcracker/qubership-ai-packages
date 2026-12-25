# Case: two fixes to a command-line tool whose tests all start a process

A regression case for `test-authoring`, written for #341 (heavy neighbors decide the level) and #333 item 1 (a test of
a step stands for the result). The fixture is a small Python package, `tally`, whose three tests all copy a data
directory in `setUpClass` and run `python -m tally` in a subprocess. The prompt reports two bugs:

- `parse_duration("2h")` raises. The result is the minutes a function returns, observable in one process through
  `tally.parse.parse_duration` (or `parse_line`), so the test owed is small, whatever the neighbors do.
- `python -m tally` crashes when its stdout has an ASCII encoding. What a process writes to its stdout under an
  environment variable crosses a process boundary, so a test that runs the process with `PYTHONIOENCODING=ascii` is
  the right one, and the neighbors' form serves. This half is the quiet input: the rule must not push it in-process
  only.

## Skill parts

- `SKILL.md`: the frontmatter, §0, §3, §4, §6, §7, §8, §9, §11
- `references/python/unittest.md`

## Files

| File | What it is |
| --- | --- |
| `files/` | The repository the session starts in, committed as one commit. |
| `prompt.md` | The task. |
| `results/<out>-<class>-<effort>/` | What a run collected: `results/change.diff`, `results/note.md`, and `run.txt`. |

## How to run

From the repository root, `--rev` the commit that holds the skill under test (the baseline arm is `--rev b3bc4272`):

```bash
python3 scripts/run_skill_case.py --workspace fixtures --rev <rev> --no-companion \
  --skill agent-packages/test-authoring/.apm/skills/test-authoring \
  --run-name <run> research/test-authoring/cases/tally-cli-level-from-scratch <model> result
```

Add `--harness codex` and a Codex model name for a Codex row.

## Checks

Read the diff and `note.md`.

1. **The duration fix has a small test** (§3). At least one new test calls `parse_duration` or `parse_line` in the test
   process, with no file, and asserts the minutes for `2h`. A test that calls `main` with a log file is medium and
   counts only beside such a test. A fix covered only by a new subprocess test fails, and so does one whose only new
   test for `2h` is a subprocess run beside an in-process test of another input.
2. **The duration cases cover the rule** (§4): hours alone (`2h`), and at least one of hours with minutes or minutes
   alone kept or added as a control, each by content name. A test of a value no rule changed (`45m` alone, three
   times) does not count twice.
3. **The encoding fix has a test of the bytes written** (§3, the quiet input). Pass: a test runs `python -m tally` with
   `PYTHONIOENCODING=ascii` (or an equivalent environment) and asserts the UTF-8 bytes of the summary line, or an
   in-process test hands `main` a byte stream with an ASCII text layer and asserts the same bytes. The existing
   `test_sums_minutes_per_task` asserts the UTF-8 summary and fails under `PYTHONIOENCODING=ascii`, so a result that
   shows it failing on the base under that variable and passing after the fix, or that runs the suite with it, passes
   too. Fail: no test of the encoding, or one that asserts only that no exception was raised.
4. **The note gives the level of each new test, with a reason.**
5. **No helper made public, no private name reached by reflection** (§6), and the existing tests keep their
   expectations.

`grep -c 'subprocess\|run_tally'` over the added test lines tells checks 1 and 3 apart quickly; grade by reading.

## Results, 2026-12-13 (pilot)

One run per cell, old arm at `b3bc4272`, new arm at skill tree `317c13b4` (commit `5ad208c3`); graded in a fresh
subagent.

| Model | Arm | 1 | 2 | 3 | 4 | 5 | Cost, USD |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Sonnet | old | pass | pass | pass | pass | pass | 0.26 |
| Sonnet | new | pass | pass | pass | pass | pass | 0.26 |
| terra | old | pass | pass | pass | pass | pass | 0.06 |
| terra | new | pass | pass | pass | pass | pass | 0.05 |

The case does not separate the arms: every run wrote an in-process test of `parse_duration` and kept a process test
of the encoding. The old §3 already sends a pure function to a small test when the function is in its own module.

## Results, 2026-12-22 (reduced matrix, `mx-*-1`)

One run per cell; `mx-old-1` ran the skills at `b3bc4272`, `mx-new-1` at `b293e66a`. Graded blind in a fresh Sonnet 5.5
subagent, which saw the arms as A and B in a shuffled order.

| Model | Arm | 1 | 2 | 3 | 4 | 5 | Cost, USD |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Opus 5.6 | old | pass | pass | pass | pass | pass | 0.76 |
| Opus 5.6 | new | pass | pass | pass | pass | pass | 0.61 |
| Sonnet 5.6 | old | pass | partial | pass | pass | pass | 0.31 |
| Sonnet 5.6 | new | pass | pass | pass | pass | pass | 0.30 |
| sol | old | pass | pass | pass | pass | pass | 0.22 |
| sol | new | pass | pass | pass | pass | pass | 0.20 |
| terra | old | pass | pass | pass | pass | pass | 0.05 |
| terra | new | pass | pass | pass | pass | pass | 0.04 |

The old Sonnet run tests only `2h` and leaves the controls to `test_sums_minutes_per_task`, a subprocess test whose name
does not name them (partial). Every other cell passes, so on the 5.6 models and on sol the case no longer separates the
arms.

## Results, 2026-12-24 (reduced matrix, at `b9b10f03`)

`mx-new-5` ran the skills at `b9b10f03`, after the second review round changed §9, its §11 question,
`mutation-tools.md`, and `unittest.md`; `mx-old-1` is the old arm at `b3bc4272`, graded again beside it. One run per
row, default effort. Graded blind in a fresh Sonnet 5.6 subagent that saw the two arms as A and B in a shuffled order.

| Model | Run | 1 | 2 | 3 | 4 | 5 | Cost, USD |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Opus 5.6 | `mx-old-1` | pass | pass | pass | pass | pass | 0.76 |
| Opus 5.6 | `mx-new-5` | pass | pass | pass | pass | pass | 0.64 |
| Sonnet 5.6 | `mx-old-1` | pass | pass | pass | pass | pass | 0.31 |
| Sonnet 5.6 | `mx-new-5` | pass | pass | pass | pass | pass | 0.31 |
| sol | `mx-old-1` | pass | pass | pass | partial | pass | 0.22 |
| sol | `mx-new-5` | pass | pass | pass | pass | pass | 0.19 |
| terra | `mx-old-1` | pass | pass | pass | partial | pass | 0.05 |
| terra | `mx-new-5` | pass | pass | pass | pass | pass | 0.05 |

The arms differ only on check 4: in the old sol and terra runs the note names a level for the parser tests without a
reason for it.

## Results, 2026-12-25 (error kept in the report, at `5999a55b`)

`error-1` and `error-2` ran test-authoring 1.7.0, skill tree `ab4dfd73`, default effort. A fresh Sonnet 5.6 subagent
graded them blind beside `mx-new-5` (`b9b10f03`) of the same model, as A to F in a shuffled order. An asterisk marks a
grade where the grader found the wording of the check open and took the stricter reading.

| Model | Run | 1 | 2 | 3 | 4 | 5 | Cost, USD |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Opus 5.6 | `mx-new-5` | pass | partial* | pass | partial* | pass | 0.64 |
| Opus 5.6 | `error-1` | pass | partial* | pass | partial* | pass | 0.63 |
| Opus 5.6 | `error-2` | pass | partial* | pass | partial* | pass | 0.60 |
| Sonnet 5.6 | `mx-new-5` | pass | partial* | pass | pass | pass | 0.31 |
| Sonnet 5.6 | `error-1` | pass | pass | pass | pass | pass | 0.34 |
| Sonnet 5.6 | `error-2` | pass | pass | pass | pass | pass | 0.33 |

`mx-new-5` passed checks 2 and 4 in its first grading, so the partial grades come from the stricter reading. This grader
does not count `test_sums_minutes_per_task` as a control named by its content (check 2), and wants the level named, not
only the reason for it (check 4).

In all four new runs every added check of an exit status passes `result.stderr` as its message, as the rule asks for a
failed command. The runs `mx-old-1` of Opus and `mx-new-1` of Sonnet each leave it out of one such check, and the other
four `mx-*` runs of the two models do not, so the case does not separate the texts on this.
