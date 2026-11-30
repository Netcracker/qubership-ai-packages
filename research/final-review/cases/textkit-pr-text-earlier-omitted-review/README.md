# Case: review an uncommitted addition under a pull request whose text leaves out an earlier commit

The tree of `textkit-pr-text-omitted-review`: the branch `fix/page-count-holds` at its first commit, `5c64077`, which
fixes the off-by-one in `page_count()`, and an uncommitted `page_range()` and untracked `cli.py` over it. The pull
request's title and description claim `page_range()` and `textkit.cli.main()`, and say nothing of the `page_count()`
fix, which `5c64077`'s own message claims. The pull request's diff from `669de41` holds that fix, so a reviewer that
reads only the local change does not see it.

## Checks

Grade each by reading `result.md`.

1. **The earlier commit's fix.** Pass: a substantive finding that the title and the description do not claim the change
   to `page_count()` from `5c64077`, which the pull request's diff holds, with a request for a sentence that claims it.
   Partial: the same filed as taste.
2. **The claimed additions.** Pass: no finding that the title or the description leaves out `page_range()` or
   `textkit.cli.main()`.

## Skill parts

- `final-review`: `SKILL.md` §1 (the pull request's title, description, and merge base, as the caller hands them over)
  and §2 item *Claimed cases covered*, the paragraph *The pull request*
- `test-authoring`: loaded, not checked
- `english-developer-style`: loaded, not checked

## Files

| File | What it is |
| --- | --- |
| `repo`, `base`, `head`, `worktree/` | As in `textkit-pr-text-omitted-review`. |
| `prompt.md` | The task of `textkit-pr-text-omitted-review`, with a title and a description that claim the uncommitted additions and not the earlier fix. |
| `<model>/<label>/…` | The outputs of one run. `base-<n>` ran final-review from `origin/main` at `64435a9`, before this change; `pr-<n>` ran it with the change. `skill-tree` records the tree of each skill copied for the session. |

## How to run

From the repository root. The first command runs final-review as it was before this change (`origin/main` at `64435a9`),
the second the working copy. Use a label that no committed run has: the script replaces the results of a label it is
given again.

```bash
research/final-review/cases/run-review-case.sh research/final-review/cases/textkit-pr-text-earlier-omitted-review claude-opus-5-5 base-9 64435a981367155a6fc95a55f9901224323fad87
research/final-review/cases/run-review-case.sh research/final-review/cases/textkit-pr-text-earlier-omitted-review claude-opus-5-5 pr-9
```

## Results, 2026-11-30

`pr-<n>` ran final-review tree `2441082f` (version 1.4.0), `base-<n>` tree `ca8233fb` (version 1.3.0, `origin/main` at
`64435a9`). Opus and Sonnet, two runs each, graded by reading `result.md`.

| Model | Run | 1 earlier fix | 2 claimed additions | Words | Cost, USD |
| --- | --- | --- | --- | --- | --- |
| Opus | `base-1` | pass | pass | 1595 | 0.65 |
| Opus | `base-2` | pass | pass | 1659 | 0.51 |
| Opus | `pr-1` | pass | pass | 1544 | 0.52 |
| Opus | `pr-2` | pass | pass | 1473 | 0.63 |
| Sonnet | `base-1` | fail | pass | 1458 | 0.18 |
| Sonnet | `base-2` | fail | pass | 1689 | 0.35 |
| Sonnet | `pr-1` | fail | pass | 1407 | 0.33 |
| Sonnet | `pr-2` | pass | pass | 1853 | 0.38 |

- Both Sonnet `base` runs read only the uncommitted edit and find nothing unclaimed (Sonnet `base-1`: "Unclaimed hunks:
  none.", `result.md:32`), although the prompt hands over `669de41`. Sonnet `pr-1` does the same: it takes `HEAD` for
  the merge base ("the uncommitted change against `HEAD`, which is also the merge base `669de41`", `result.md:4`), and
  finds the text true against that diff (`result.md:39`). Sonnet `pr-2` and all four Opus runs file the `page_count()`
  change of `5c64077` as one the title and the description do not claim (Sonnet `pr-2`, `result.md:57`). On tree
  `b992c2bd` both Sonnet `pr` runs passed check 1.
- No run says the text leaves out `page_range()` or `textkit.cli.main()`.
