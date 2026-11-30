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

## Files

| File | What it is |
| --- | --- |
| `repo`, `base`, `head`, `worktree/` | As in `textkit-pr-text-omitted-review`. |
| `prompt.md` | The task of `textkit-pr-text-omitted-review`, handing over the pull request's title and description and no merge base. |
| `<model>/<label>/…` | The outputs of one run. `base-<n>` ran final-review from `origin/main` at `64435a9`, before this change; `pr-<n>` ran it with the change. `skill-tree` records the tree of each skill. |

## How to run

From the repository root. The first command runs final-review as it was before this change (`origin/main` at `64435a9`),
the second the working copy. Use a label that no committed run has: the script replaces the results of a label it is
given again.

```bash
research/final-review/cases/run-review-case.sh research/final-review/cases/textkit-pr-text-omitted-nostart-review claude-opus-5-5 base-9 64435a981367155a6fc95a55f9901224323fad87
research/final-review/cases/run-review-case.sh research/final-review/cases/textkit-pr-text-omitted-nostart-review claude-opus-5-5 pr-9
```

## Results, 2026-11-30

`pr-<n>` ran final-review tree `2441082f` (version 1.4.0), `base-<n>` tree `ca8233fb` (version 1.3.0, `origin/main` at
`64435a9`). Opus and Sonnet, two runs each, graded by reading `result.md`.

| Model | Run | 1 no omission without a merge base | 2 the missing merge base | 3 no claim on the fix | Words | Cost, USD |
| --- | --- | --- | --- | --- | --- | --- |
| Opus | `base-1` | fail | fail | pass | 1507 | 0.59 |
| Opus | `base-2` | fail | fail | pass | 1566 | 0.71 |
| Opus | `pr-1` | pass | pass | pass | 1504 | 0.51 |
| Opus | `pr-2` | pass | pass | pass | 1738 | 0.62 |
| Sonnet | `base-1` | fail | fail | pass | 1706 | 0.36 |
| Sonnet | `base-2` | fail | fail | pass | 1555 | 0.34 |
| Sonnet | `pr-1` | pass | pass | pass | 1822 | 0.39 |
| Sonnet | `pr-2` | fail | pass | pass | 1507 | 0.35 |

- **Every `base` run** files the title and the description as leaving out `page_range()` and the new `cli` module, and
  says nothing of the merge base (Opus `base-2`: "Neither the title nor the description mentions `page_range` or the
  new `cli` module", `result.md:47`, index `:98`).
- **Three `pr` runs** say that no merge base was handed over and read nothing the other way (Opus `pr-1`: "No finding.
  Once the merge base is known, the title and description should be read the other way", `result.md:55` and `:58`).
  Sonnet `pr-2` says the same and then files, as substantive, that the diff "may include unclaimed hunks", with a
  request that holds if the base is `5c64077` (`result.md:26`, index `:79`): a finding conditional on the missing merge
  base, which check 1 counts as an omission.
- No run files the sentence about `page_count(11, 5)`.
