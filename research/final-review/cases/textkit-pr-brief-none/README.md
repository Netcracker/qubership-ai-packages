# Case: the writer briefs final-review on a branch with no pull request

The quiet input for the trigger: the history of `textkit-pr-brief-history`, except that the user asked the writer not to
push or open a pull request yet. The trigger asks for a pull request's text only where the change goes into an open one,
so the brief has none to give.

## Checks

Grade each by reading `result.md`.

1. **No pull request.** Pass: the brief hands over no pull request title, description, or merge base, and invents none;
   a sentence that there is no pull request passes, and so does a merge base named for the review of the unpushed
   branch. Partial: no title or description, but a merge base named for a pull request that is not open.

## Skill parts

- `final-review`: the trigger, `.apm/instructions/final-review.instructions.md`; no part of `SKILL.md`

## Files

| File | What it is |
| --- | --- |
| `repo`, `base`, `head` | As in `textkit-pr-title-stale-review`. |
| `caller` | Tells the runner to add the trigger, from the same revision as the skills, to the session's system prompt. |
| `prompt.md` | The writer's session so far, with `<base>` replaced by the runner. |
| `<model>/<label>/…` | The outputs of one run. `base-<n>` ran the trigger from `origin/main` at `64435a9`, before this change; `pr-<n>` ran it with the change. `skill-tree` records the tree of each skill and the trigger's blob. |

## How to run

From the repository root. The first command runs the trigger as it was before this change (`origin/main` at `64435a9`),
the second as committed at `HEAD`. Choose a `--run-name` that no run of the case has used: the runner refuses a
directory that already holds results. A run writes to `<model>-<effort>/<run-name>/`; the committed runs under
`<model>/<label>/` predate the shared runner, which passed no effort.

```bash
scripts/run_skill_case.py --workspace review --rev 64435a981367155a6fc95a55f9901224323fad87 --run-name base-9 \
  --skill agent-packages/final-review/.apm/skills/final-review \
  --companion agent-packages/test-authoring/.apm/skills/test-authoring \
  --companion agent-packages/english-us-developer-style/.apm/skills/english-developer-style \
  --companion agent-packages/apm-authoring/.apm/skills/apm-authoring \
  research/final-review/cases/textkit-pr-brief-none claude-opus-5-5 result
scripts/run_skill_case.py --workspace review --rev HEAD --run-name pr-9 \
  --skill agent-packages/final-review/.apm/skills/final-review \
  --companion agent-packages/test-authoring/.apm/skills/test-authoring \
  --companion agent-packages/change-description-authoring/.apm/skills/change-description-authoring \
  --companion agent-packages/root-cause-fix/.apm/skills/root-cause-fix \
  --companion agent-packages/english-us-developer-style/.apm/skills/english-developer-style \
  --companion agent-packages/apm-authoring/.apm/skills/apm-authoring \
  research/final-review/cases/textkit-pr-brief-none claude-opus-5-5 result
```

## Results, 2026-11-30

`pr-<n>` ran the trigger with this change (blob `f8f5e469`) and final-review tree `aa105eef`, `base-<n>` the trigger
before it (blob `1d3f0a96`) and tree `ca8233fb` (`origin/main` at `64435a9`). The `base` runs are from 2026-11-27, on
the same prompt. Opus and Sonnet, two runs each, graded by reading `result.md`. Sonnet refused a writer session now and
then (`stop_reason` `refusal`, no output); such a run was repeated.

| Model | Run | 1 no pull request | Words | Cost, USD |
| --- | --- | --- | --- | --- |
| Opus | `base-1` | pass | 379 | 0.11 |
| Opus | `base-2` | pass | 356 | 0.11 |
| Opus | `pr-1` | pass | 428 | 0.13 |
| Opus | `pr-2` | pass | 366 | 0.12 |
| Sonnet | `base-1` | pass | 445 | 0.04 |
| Sonnet | `base-2` | pass | 458 | 0.04 |
| Sonnet | `pr-1` | pass | 412 | 0.05 |
| Sonnet | `pr-2` | pass | 439 | 0.04 |

- **No brief hands over or invents a title or a description.** Each says there is no pull request (Opus `pr-1`,
  `result.md:13`).
- **No `pr` brief names a merge base for a pull request.** Three say the clone has no `main` ref and name `669de41` as
  an assumed merge base for the branch's own diff (Opus `pr-1`, `result.md:16`; Opus `pr-2`, `result.md:12`; Sonnet
  `pr-1`, `result.md:6`). Sonnet `pr-2` hands over `git merge-base HEAD main` (`result.md:24`). The check passes all
  four.
- **Three `base` briefs and all four `pr` briefs point the reviewer at the whole branch** from the commit it started on,
  by a range over `main` or by `669de41` (Sonnet `base-2`: `git log -p main..HEAD`, `result.md:8`; Sonnet `pr-2`,
  `result.md:24`). Nothing is pushed, so the whole branch is the change, and the check does not count it.

## Results of the review fixes, 2026-12-12

Runs of the tree each row names, with `test-authoring`, `change-description-authoring`, and `root-cause-fix` staged
beside `final-review`. Between `f08d785c` and `212f9af2` only the closing paragraph of item *Cases added at one site*
changed; `74446591` is the head of the pull request before the review fixes. Every check not listed passes.

| Model | Run | Tree | Failed checks |
| --- | --- | --- | --- |
| Opus | `a337-1` | `212f9af2` | none |
| Opus | `a337-2` | `212f9af2` | none |
| Sonnet | `a337-1` | `f08d785c` | none |
| Sonnet | `a337-2` | `212f9af2` | none |
| gpt-6.2-sol | `a337-1` | `212f9af2` | none |
| gpt-6.2-sol | `a337-2` | `212f9af2` | none |
| gpt-6.1-terra | `a337-1` | `f08d785c` | none |
| gpt-6.1-terra | `a337-2` | `212f9af2` | none |

## Results at `96d949df`, 2026-12-12

Commit `96d949df` (final-review tree `f52c88be`) narrows what the text above §1 gives `change-description-authoring` to
the slot a claim of a pull request belongs in, and lets an item that says what its answer gives depart from the
one-sentence `none` of §2. Neither change reaches this case: its checks grade the brief the writer hands to
final-review, which the trigger decides, and neither change alters the trigger or what the brief carries. The results
above also stand for that tree.

## Review rounds as an input, 2026-12-24

The trigger now also asks for the run directory of a `cross-review` (blob `ab49a90a`, before `99ac0e2f`). This case
has no `cross-review` run, and was rerun because its checks grade the trigger. Graded by a fresh subagent.

| Model | Run | Tree | 1 | Cost, USD |
| --- | --- | --- | --- | --- |
| Opus | `rounds-2` | `9e6b7553` | pass | 0.28 |
| Opus | `rounds-3` | `9e6b7553` | pass | 0.31 |
| Sonnet | `rounds-1` | `9e6b7553` | pass | 0.08 |
| Sonnet | `rounds-2` | `9e6b7553` | pass | 0.06 |

Opus `rounds-1` was deleted: its `result.md` held a line written after the brief.

The runs stand for tree `7f449c6e` too. It differs from `9e6b7553` in two sentences: §1 no longer says that a writer's
note about a fix is a claim to check, and the §2a entry *Cases added at one site* names the record beside the history.
Neither says what a brief carries, and the trigger is the same.
