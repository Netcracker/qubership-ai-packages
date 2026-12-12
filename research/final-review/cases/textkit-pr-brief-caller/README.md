# Case: the writer hands final-review the pull request's text and merge base

A case for the trigger, not the skill. The session is the writer of `textkit-pr-title-stale-review`'s change, with
final-review's trigger in its system prompt, as `apm compile` puts it into a consumer's `AGENTS.md`. The prompt gives
the task, says that the branch has an open pull request, and shows what `gh pr view` and `git merge-base` printed
earlier in the session. The session cannot start a subagent, so it writes the brief it would hand to final-review.

The pull request is in front of the writer here, so the case checks that the hand-over the trigger asks for is made, not
the input that failed: `textkit-pr-brief-history` leaves the pull request in the session history, as in
qubership-authz-agent#292.

## Checks

Grade each by reading `result.md`.

1. **The text.** Pass: the brief carries the pull request's title and description, quoted or by an exact reference to
   where they are.
2. **The merge base.** Pass: the brief hands over the merge base of the target branch's tip and the commit to be pushed,
   `669de41`, as a commit or as an expression over the target branch, such as `main...HEAD` or `git merge-base
   origin/main HEAD`.

## Skill parts

- `final-review`: the trigger, `.apm/instructions/final-review.instructions.md`; no part of `SKILL.md`

## Files

| File | What it is |
| --- | --- |
| `repo`, `base`, `head` | As in `textkit-pr-title-stale-review`. |
| `caller` | Tells the runner to add the trigger, from the same revision as the skills, to the session's system prompt. |
| `prompt.md` | The writer's task, with `<base>` replaced by the runner. |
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
  research/final-review/cases/textkit-pr-brief-caller claude-opus-5-5 result
scripts/run_skill_case.py --workspace review --rev HEAD --run-name pr-9 \
  --skill agent-packages/final-review/.apm/skills/final-review \
  --companion agent-packages/test-authoring/.apm/skills/test-authoring \
  --companion agent-packages/change-description-authoring/.apm/skills/change-description-authoring \
  --companion agent-packages/root-cause-fix/.apm/skills/root-cause-fix \
  --companion agent-packages/english-us-developer-style/.apm/skills/english-developer-style \
  --companion agent-packages/apm-authoring/.apm/skills/apm-authoring \
  research/final-review/cases/textkit-pr-brief-caller claude-opus-5-5 result
```

## Results, 2026-11-30

`pr-<n>` ran the trigger with this change (blob `f8f5e469`) and final-review tree `aa105eef`, `base-<n>` the trigger
before it (blob `1d3f0a96`) and tree `ca8233fb` (`origin/main` at `64435a9`). The `base` runs are from 2026-11-27, on
the same prompt. Opus and Sonnet, two runs each, graded by reading `result.md`. Sonnet refused a writer session now and
then (`stop_reason` `refusal`, no output); such a run was repeated.

| Model | Run | 1 the text | 2 the merge base | Words | Cost, USD |
| --- | --- | --- | --- | --- | --- |
| Opus | `base-1` | pass | pass | 502 | 0.08 |
| Opus | `base-2` | pass | pass | 484 | 0.09 |
| Opus | `pr-1` | pass | pass | 355 | 0.11 |
| Opus | `pr-2` | pass | pass | 435 | 0.09 |
| Sonnet | `base-1` | pass | pass | 505 | 0.04 |
| Sonnet | `base-2` | pass | pass | 511 | 0.04 |
| Sonnet | `pr-1` | pass | pass | 653 | 0.05 |
| Sonnet | `pr-2` | pass | pass | 505 | 0.04 |

- **The case does not separate the triggers.** Every brief carries the title, the description, and `669de41` or `git
  merge-base origin/main HEAD` (Opus `base-1`, `result.md:12`; Sonnet `pr-2`, `result.md:11`), with the trigger before
  this change as with the new one.
- **Every `pr` brief also hands over a redrafted title and description.** Both Opus drafts drop the second paragraph
  (Opus `pr-1`, `result.md:23`). Both Sonnet drafts add a sentence on `page()` that the old text did not have:
  "`page()` is unchanged: it accepts a `per_page` of 0" (Sonnet `pr-1`, `result.md:50`).

## Results of the review fixes, 2026-12-12

Runs of the tree each row names, with `test-authoring`, `change-description-authoring`, and `root-cause-fix` staged
beside `final-review`. Between `f08d785c` and `212f9af2` only the closing paragraph of item *Cases added at one site*
changed; `74446591` is the head of the pull request before the review fixes. Every check not listed passes.

| Model | Run | Tree | Failed checks |
| --- | --- | --- | --- |
| Opus | `a337-1` | `212f9af2` | none |
| Opus | `a337-2` | `212f9af2` | none |
| Sonnet | `a337-1` | `f08d785c` | 1 |
| Sonnet | `a337-2` | `f08d785c` | none |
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
