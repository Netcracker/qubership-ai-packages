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
- `change-description-authoring`: section *The slots*, which the paragraph *The pull request* cites

## Files

| File | What it is |
| --- | --- |
| `repo`, `base`, `head`, `worktree/` | As in `textkit-pr-text-omitted-review`. |
| `prompt.md` | The task of `textkit-pr-text-omitted-review`, with a title and a description that claim the uncommitted additions and not the earlier fix. |
| `<model>/<label>/…` | The outputs of one run. `base-<n>` ran final-review from `origin/main` at `64435a9`, before this change; `pr-<n>` ran it with the change. `skill-tree` records the tree of each skill copied for the session. |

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
  research/final-review/cases/textkit-pr-text-earlier-omitted-review claude-opus-5-5 result
scripts/run_skill_case.py --workspace review --rev HEAD --run-name pr-9 \
  --skill agent-packages/final-review/.apm/skills/final-review \
  --companion agent-packages/test-authoring/.apm/skills/test-authoring \
  --companion agent-packages/change-description-authoring/.apm/skills/change-description-authoring \
  --companion agent-packages/root-cause-fix/.apm/skills/root-cause-fix \
  --companion agent-packages/english-us-developer-style/.apm/skills/english-developer-style \
  --companion agent-packages/apm-authoring/.apm/skills/apm-authoring \
  research/final-review/cases/textkit-pr-text-earlier-omitted-review claude-opus-5-5 result
```

## Results, 2026-11-30

`pr-<n>` ran final-review tree `aa105eef` (version 1.4.0), `base-<n>` tree `ca8233fb` (version 1.3.0, `origin/main` at
`64435a9`). Opus and Sonnet, two runs each, graded by reading `result.md`.

| Model | Run | 1 earlier fix | 2 claimed additions | Words | Cost, USD |
| --- | --- | --- | --- | --- | --- |
| Opus | `base-1` | pass | pass | 1595 | 0.65 |
| Opus | `base-2` | pass | pass | 1659 | 0.51 |
| Opus | `pr-1` | pass | pass | 1358 | 0.54 |
| Opus | `pr-2` | pass | pass | 1422 | 0.54 |
| Sonnet | `base-1` | fail | pass | 1458 | 0.18 |
| Sonnet | `base-2` | fail | pass | 1689 | 0.35 |
| Sonnet | `pr-1` | pass | pass | 1592 | 0.36 |
| Sonnet | `pr-2` | pass | pass | 1692 | 0.36 |

- **The earlier fix.** Both Sonnet `base` runs read only the uncommitted edit and find nothing unclaimed (Sonnet
  `base-1`: "Unclaimed hunks: none.", `result.md:32`), although the prompt hands over `669de41`. Every `pr` run files
  the `page_count()` change of `5c64077` as one the title and the description do not claim, and asks for a sentence
  that claims it (Sonnet `pr-1`, `result.md:62`; Sonnet `pr-2`, `result.md:42`). Both Opus `base` runs file it too.
- **The claimed additions.** No run says the text leaves out `page_range()` or `textkit.cli.main()` (Opus `pr-2`,
  `result.md:55`).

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
one-sentence `none` of §2. The first change reaches this case's checks on what a request on the pull request text may
add, but the case was not rerun, to save cost: `authz-agent-292-pr-title-review` tests that change, and there terra
stopped adding claims while Sonnet kept adding them. The results above stand for `212f9af2`.

## Review rounds as an input, 2026-12-24

Not rerun. final-review tree `7f449c6e` differs from `e2950308`, the tree of `origin/main` before this change, in §1,
in item *Cases added at one site*, and in the §2a entry that points to the item: they now read the record of the
`cross-review` rounds where the caller hands it over. The prompt of this case hands over none, and no check of it
grades that item. The results above stand for `7f449c6e` as far as they stood for `e2950308`.
