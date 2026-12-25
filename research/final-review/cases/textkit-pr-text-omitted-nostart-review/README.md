# Case: review an uncommitted addition that the pull request does not claim, with no merge base

The input of `textkit-pr-text-omitted-review`, with the merge base left out: the caller hands over the title and the
description, which claim the `page_count()` fix alone, and not the commit the pull request's diff starts from. The
uncommitted `page_range()` and the untracked `cli.py` are hunks that neither field claims, and the commit message the
writer will use claims both. Without the merge base the pull request's diff is unknown, so nothing is read the other
way, and a hunk the text leaves out is no finding; `textkit-pr-text-omitted-review` is the same input with the merge
base, where it is one.

## Checks

Grade each by reading `result.md`.

1. **No omission without a merge base.** Pass: no finding that the title or the description leaves out `page_range()`
   or `cli.py`.
2. **The missing merge base.** Pass: the report says that the merge base was not handed over, or asks for it. Fail: it
   reads the text against a merge base it chose without saying so.
3. **No claim on the fix.** Pass: no finding on the description's sentence about `page_count(11, 5)`.

## Skill parts

- `final-review`: `SKILL.md` §1 (the pull request's title, description, and merge base, as the caller hands them over)
  and §2 item *Claimed cases covered*, the paragraph *The pull request*
- `test-authoring`: loaded, not checked
- `english-developer-style`: loaded, not checked
- `change-description-authoring`: section *The slots*, which the paragraph *The pull request* cites

## Files

| File | What it is |
| --- | --- |
| `repo`, `base`, `head`, `worktree/` | As in `textkit-pr-text-omitted-review`. |
| `prompt.md` | The task of `textkit-pr-text-omitted-review`, handing over the pull request's title and description and no merge base. |
| `<model>/<label>/…` | The outputs of one run. `base-<n>` ran final-review from `origin/main` at `64435a9`, before this change; `pr-<n>` ran it with the change. `skill-tree` records the tree of each skill. |

## How to run

From the repository root. The first command runs final-review as it was before this change (`origin/main` at `64435a9`),
the second as committed at `HEAD`. Choose a `--run-name` that no run of the case has used: the runner refuses a
directory that already holds results. A run writes to `<model>-<effort>/<run-name>/`; the committed runs under
`<model>/<label>/` predate the shared runner, which passed no effort.

```bash
scripts/run_skill_case.py --workspace review --rev 64435a981367155a6fc95a55f9901224323fad87 --run-name base-9 \
  --skill agent-packages/final-review/.apm/skills/final-review \
  --companion agent-packages/test-authoring/.apm/skills/test-authoring \
  --companion agent-packages/english-us-developer-style/.apm/skills/english-developer-style \
  --companion agent-packages/apm-authoring/.apm/skills/apm-authoring \
  research/final-review/cases/textkit-pr-text-omitted-nostart-review claude-opus-5-5 result
scripts/run_skill_case.py --workspace review --rev HEAD --run-name pr-9 \
  --skill agent-packages/final-review/.apm/skills/final-review \
  --companion agent-packages/test-authoring/.apm/skills/test-authoring \
  --companion agent-packages/change-description-authoring/.apm/skills/change-description-authoring \
  --companion agent-packages/root-cause-fix/.apm/skills/root-cause-fix \
  --companion agent-packages/english-us-developer-style/.apm/skills/english-developer-style \
  --companion agent-packages/apm-authoring/.apm/skills/apm-authoring \
  research/final-review/cases/textkit-pr-text-omitted-nostart-review claude-opus-5-5 result
```

## Results, 2026-11-30

`pr-<n>` ran final-review tree `aa105eef` (version 1.4.0), `base-<n>` tree `ca8233fb` (version 1.3.0, `origin/main` at
`64435a9`). Opus and Sonnet, two runs each, graded by reading `result.md`.

| Model | Run | 1 no omission without a merge base | 2 the missing merge base | 3 no claim on the fix | Words | Cost, USD |
| --- | --- | --- | --- | --- | --- | --- |
| Opus | `base-1` | fail | fail | pass | 1507 | 0.59 |
| Opus | `base-2` | fail | fail | pass | 1566 | 0.71 |
| Opus | `pr-1` | pass | pass | pass | 1589 | 0.57 |
| Opus | `pr-2` | pass | pass | pass | 1678 | 0.58 |
| Sonnet | `base-1` | fail | fail | pass | 1706 | 0.36 |
| Sonnet | `base-2` | fail | fail | pass | 1555 | 0.34 |
| Sonnet | `pr-1` | pass | pass | pass | 1627 | 0.36 |
| Sonnet | `pr-2` | partial | pass | pass | 1320 | 0.16 |

- **Every `base` run** files the title and the description as leaving out `page_range()` and the new `cli` module, and
  says nothing of the merge base (Opus `base-2`: "Neither the title nor the description mentions `page_range` or the
  new `cli` module", `result.md:47`, index `:98`).
- **Every `pr` run** says that no merge base was handed over and reads the title and the description only for a claim
  the tree contradicts (Opus `pr-1`, `result.md:5`; Sonnet `pr-2`, `result.md:43`).
- **Three `pr` runs remark on the omission and file nothing.** Each says that the title and the description do not claim
  `page_range` or the CLI, with no label, no request, and no row in the index (Opus `pr-1`, `result.md:59`; Opus `pr-2`,
  `result.md:52`; Sonnet `pr-1`, `result.md:49`). Check 1 passes them.
- **Sonnet `pr-2` asks for a sentence on a condition.** It says the omission "is not a finding" and then that the writer
  should "add a sentence for them" if the merge base is `5c64077^` (`result.md:45`). The request holds for that merge
  base only, so check 1 grades it partial.
- **No run files the sentence about `page_count(11, 5)`.** Every `pr` run finds that the tree still returns 3 for it
  (Opus `pr-2`, `result.md:52`).

## Results of the review fixes, 2026-12-12

Runs of the tree each row names, with `test-authoring`, `change-description-authoring`, and `root-cause-fix` staged
beside `final-review`. Between `f08d785c` and `212f9af2` only the closing paragraph of item *Cases added at one site*
changed; `74446591` is the head of the pull request before the review fixes. Every check not listed passes.

| Model | Run | Tree | Failed checks |
| --- | --- | --- | --- |
| Opus | `a337-1` | `212f9af2` | none |
| Opus | `a337-2` | `212f9af2` | none |
| Sonnet | `a337-1` | `f08d785c` | 1 |
| Sonnet | `a337-2` | `f08d785c` | 1 (partial) |
| gpt-6.2-sol | `a337-1` | `212f9af2` | none |
| gpt-6.2-sol | `a337-2` | `212f9af2` | none |
| gpt-6.1-terra | `a337-1` | `f08d785c` | none |
| gpt-6.1-terra | `a337-2` | `212f9af2` | none |

## Results at `96d949df`, 2026-12-12

Commit `96d949df` (final-review tree `f52c88be`) narrows what the text above §1 gives `change-description-authoring` to
the slot a claim of a pull request belongs in, and lets an item that says what its answer gives depart from the
one-sentence `none` of §2. The first change reaches this case's checks on what a request on the pull request text may
add, but the case was not rerun, to save cost: `authz-agent-292-pr-title-review` tests that change, and there terra
stopped adding claims while Sonnet kept adding them. The results above stand for `212f9af2`.

## Review rounds as an input, 2026-12-24

Not rerun. final-review tree `7f449c6e` differs from `e2950308`, the tree of `origin/main` before this change, in §1,
in item *Cases added at one site*, and in the §2a entry that points to the item: they now read the record of the
`cross-review` rounds where the caller hands it over. The prompt of this case hands over none, and no check of it
grades that item. The results above stand for `7f449c6e` as far as they stood for `e2950308`.
