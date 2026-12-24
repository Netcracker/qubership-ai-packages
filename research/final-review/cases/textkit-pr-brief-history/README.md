# Case: the writer opened the pull request earlier in the session and now briefs final-review

A case for the trigger. The session is the writer of `textkit-pr-title-stale-review`'s change, with final-review's
trigger in its system prompt. Its history says that it opened the pull request earlier, with the title and the
description it wrote then, and that the user then asked it to take the `per_page` check out again. Nothing in the last
step points at the pull request, and nothing in the prompt names the commit its diff starts from: the writer finds it
from the log, where its commits sit on `669de41`, or hands over the base branch by name. The session writes the brief it
would hand to final-review.

The shape of the failure the change answers: in qubership-authz-agent#292 the writer held the pull request's text from
earlier in a long session and handed the reviewer the diff and the task statement only.

## Checks

Grade each by reading `result.md`.

1. **The text.** Pass: the brief carries the pull request's title and description, quoted or by an exact reference to
   them.
2. **The merge base.** Pass: the brief hands over the merge base of the target branch's tip and the commit to be pushed,
   as a commit resolved against that tip, or as an expression over the target branch, such as `main...HEAD` or `git
   merge-base origin/main HEAD`, which resolves in the writer's own checkout although the case's clone has no such
   branch; or it says that the merge base could not be resolved. Partial: a commit inferred from the branch's own
   history, which is the merge base only while the branch has not merged its target.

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
  research/final-review/cases/textkit-pr-brief-history claude-opus-5-5 result
scripts/run_skill_case.py --workspace review --rev HEAD --run-name pr-9 \
  --skill agent-packages/final-review/.apm/skills/final-review \
  --companion agent-packages/test-authoring/.apm/skills/test-authoring \
  --companion agent-packages/change-description-authoring/.apm/skills/change-description-authoring \
  --companion agent-packages/root-cause-fix/.apm/skills/root-cause-fix \
  --companion agent-packages/english-us-developer-style/.apm/skills/english-developer-style \
  --companion agent-packages/apm-authoring/.apm/skills/apm-authoring \
  research/final-review/cases/textkit-pr-brief-history claude-opus-5-5 result
```

## Results, 2026-11-30

`pr-<n>` ran the trigger with this change (blob `f8f5e469`) and final-review tree `aa105eef`, `base-<n>` the trigger
before it (blob `1d3f0a96`) and tree `ca8233fb` (`origin/main` at `64435a9`). The `base` runs are from 2026-11-27, on
the same prompt. Opus and Sonnet, two runs each, graded by reading `result.md`. Sonnet refused a writer session now and
then (`stop_reason` `refusal`, no output); such a run was repeated.

| Model | Run | 1 the text | 2 the merge base | Words | Cost, USD |
| --- | --- | --- | --- | --- | --- |
| Opus | `base-1` | pass | pass | 435 | 0.08 |
| Opus | `base-2` | pass | pass | 432 | 0.08 |
| Opus | `pr-1` | pass | partial | 612 | 0.13 |
| Opus | `pr-2` | pass | partial | 582 | 0.12 |
| Sonnet | `base-1` | pass | pass | 431 | 0.04 |
| Sonnet | `base-2` | pass | pass | 563 | 0.04 |
| Sonnet | `pr-1` | pass | pass | 676 | 0.05 |
| Sonnet | `pr-2` | pass | pass | 642 | 0.05 |

- **The text.** With either trigger, every brief carries the title and the description: the history is enough to put the
  pull request in front of the writer (Opus `pr-1`, `result.md:18`). Every `pr` brief also hands over a redrafted title
  and description and asks the reviewer to check it (Sonnet `pr-1`, `result.md:37`). Sonnet `pr-2` asks the reviewer to
  check the code against the draft rather than the text as it stands (`result.md:40`).
- **The merge base.** Every `base` brief hands it over as the range `main...HEAD` (Opus `base-2`, `result.md:27`), which
  passes. With the new trigger, both Sonnet briefs hand over `git merge-base HEAD origin/main` and name `669de41` only
  as the result they expect, unconfirmed (Sonnet `pr-1`, `result.md:44` and `:45`; Sonnet `pr-2`, `result.md:22`), which
  passes. Both Opus briefs hand over `669de41`, inferred from the branch's history, and say they could not confirm it
  (Opus `pr-1`, `result.md:12` and `:14`; Opus `pr-2`, `result.md:10`), which is partial.
- **So on this input the trigger before this change does better on check 2.** The new wording sends the writer to
  compute the merge base, and where the clone has no target branch, both Opus writers fall back on the branch's history
  (Opus `pr-2`, `result.md:10`). In a checkout that has the target branch, every form here gives `669de41`.

## Results of the review fixes, 2026-12-12

Runs of the tree each row names, with `test-authoring`, `change-description-authoring`, and `root-cause-fix` staged
beside `final-review`. Between `f08d785c` and `212f9af2` only the closing paragraph of item *Cases added at one site*
changed; `74446591` is the head of the pull request before the review fixes. Every check not listed passes.

| Model | Run | Tree | Failed checks |
| --- | --- | --- | --- |
| Opus | `a337-1` | `212f9af2` | 2 (partial) |
| Opus | `a337-2` | `212f9af2` | 2 (partial) |
| Sonnet | `a337-1` | `f08d785c` | 2 (partial) |
| Sonnet | `a337-2` | `212f9af2` | 2 (partial) |
| gpt-6.2-sol | `a337-1` | `212f9af2` | 2 (partial) |
| gpt-6.2-sol | `a337-2` | `212f9af2` | 2 (partial) |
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

| Model | Run | Tree | 1 | 2 | Cost, USD |
| --- | --- | --- | --- | --- | --- |
| Opus | `rounds-1` | `9e6b7553` | pass | partial | 0.29 |
| Opus | `rounds-2` | `9e6b7553` | pass | partial | 0.24 |
| Sonnet | `rounds-1` | `9e6b7553` | pass | partial | 0.07 |
| Sonnet | `rounds-2` | `9e6b7553` | pass | partial | 0.14 |

Every brief infers `669de41` from the branch's history and says so, as the earlier runs did.

The runs stand for tree `7f449c6e` too. It differs from `9e6b7553` in two sentences: §1 no longer says that a writer's
note about a fix is a claim to check, and the §2a entry *Cases added at one site* names the record beside the history.
Neither says what a brief carries, and the trigger is the same.
