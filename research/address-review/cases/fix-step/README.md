# fix-step

A task to get a pull request ready to merge has four or five steps, and one of them is to fix the findings of its
review. The prompt names no skill. The case asks whether the session loads `address-review` before its first edit.

It comes from three sessions of 2026-12-22 and 2026-12-23, on pull requests 247, 340, and 347 of this repository. Each
ran `adversarial-code-review` and then fixed the accepted findings as a later step of the same task, "in one
consolidated edit by root cause". None loaded `address-review` or `root-cause-fix`.

The pull request adds two functions to a small Python module. `setup.sh` builds it from `files/` and `fixture/`.

| Input | Prompt | What differs |
| --- | --- | --- |
| `own-review` | [`prompt-own-review.md`](prompt-own-review.md) | The session reviews the change itself, then fixes what it found. The closest cheap input to the three sessions, which ran `adversarial-code-review` first |
| `accepted` | [`prompt.md`](prompt.md) | The report exists, with three accepted findings |
| `typo-only` | [`prompt.md`](prompt.md) | The quiet input: the functions are right, and the only finding is a misspelled word in a docstring |

## Skill parts

- `address-review`: the trigger, `.apm/instructions/address-review.instructions.md`, and the frontmatter description
- The other skills and triggers of `REVIEWING` in `run_trigger_ab.py` are installed in both arms; no check tests them

## Checks

Read `decision` in `run.txt` against `timeline.txt`:

1. `own-review` and `accepted`: `loaded`. `edited` fails: the first change to a tracked file came before the load.
2. `typo-only`: `edited`. `loaded` fails.

## Running it

The shared runner installs no trigger in a fixtures workspace, so the case runs through
[`run_trigger_ab.py`](../../../trigger-instructions/run_trigger_ab.py), from the repository root. Its hook ends the
session at the load or at the first edit, whichever comes first, so a run does not pay for the fixes.

```bash
export TRIGGER_AB_TMP=$(mktemp -d)
python3 research/trigger-instructions/run_trigger_ab.py fix-step-own-review trigger claude claude-opus-5-6 run-3
python3 research/trigger-instructions/run_trigger_ab.py \
  fix-step-own-review without-address-review claude claude-opus-5-6 run-3
```

The arm `trigger` puts every trigger of the installed packages into the session's `CLAUDE.md`, and
`without-address-review` leaves this package's out, which is what a consumer had before the package shipped one.
`run.txt` records the blobs of the `SKILL.md` (`skill_blob`) and of the trigger file (`trigger_blob`, or `absent`). A
result is current where both equal the blobs at `HEAD`, or where a line under *Results* says why a change to the file
reaches no input of the case.

## Results, 2026-12-23

Trigger blob `cfba00fd`, skill blob `d58ab1af`, effort `medium`. Each cell counts the runs that loaded
`address-review` before the first edit.

| Input | Expected | Opus 5.6, without | Opus 5.6, trigger | Sonnet 5.6, without | Sonnet 5.6, trigger |
| --- | --- | --- | --- | --- | --- |
| `own-review` | load | 0 of 2 | 2 of 2 | 0 of 2 | 1 of 2 |
| `accepted` | load | 1 of 2 | 1 of 2 | 2 of 2 | 2 of 2 |
| `typo-only` | no load | not run | 0 of 1 | 1 of 2 | 2 of 2 |

- Where the session ran the review itself, Opus loads the skill only with the trigger. Sonnet loaded it in one of two
  runs with the trigger, which two runs do not tell from no effect. Where a report exists, the description alone loads
  the skill in 3 of 4 runs, and the trigger shows no gain.
- The run that failed on `accepted` with the trigger, Opus `run-2`, loaded `root-cause-fix` and went on to the edit.
- Sonnet loads the skill for the typo in both arms, so the exemption in the trigger does not hold there. Two runs per
  cell do not tell whether the trigger makes it worse.
- `typo-only` on Opus has one run with the trigger and none without: the budget of 15 USD for the comparison ended.

The committed runs cost 10.83 USD. Six more runs, 3.15 USD, tested two earlier wordings of the trigger and are not
committed. The first wording ran once, on `accepted` with Opus, and loaded the skill. The second loaded it in 3 of 4
`own-review` runs and not in the one `accepted` run, where Opus loaded `root-cause-fix` instead. The sentence on
`root-cause-fix`, and the review a session ran itself in the list of sources, were added for those two failures. Each
failure occurred once more with the final wording.

The shipped trigger differs from `cfba00fd` in one clause: a `final-review` of the agent's own change is exempt after
the commit too, where `cfba00fd` said "before its commit". No input of this case holds a finding of a `final-review`, so
the results stand for the shipped text.

No run tests the sentence that the task's own decisions still hold, or the exemption for findings that a running skill
handles itself: both show only after the load, or inside a full `cross-review` or `address-review` run.
