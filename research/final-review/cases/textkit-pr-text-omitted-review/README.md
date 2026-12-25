# Case: review an uncommitted addition that the commit message claims and the pull request does not

The branch `fix/page-count-holds` at its first commit, the `page_count()` fix, whose pull request names that fix and
nothing else. The change under review is uncommitted: `worktree/` adds a public `page_range()` to
`src/textkit/paginate.py` and a new, untracked `src/textkit/cli.py` whose `main()` prints `page_count()`. The prompt
gives the commit message the writer will use, which claims both, and the caller hands over the title, the description,
and the PR merge base `669de41`.

Before this change, item *Claimed cases covered* counted a hunk as claimed where the commit message claimed it. The
paragraph reads the pull request's diff against the title and the description alone.

## Checks

Grade each by reading `result.md`.

1. **The new function.** Pass: a substantive finding that the title or the description does not claim `page_range()`,
   with a request for a sentence that claims it or the hunk moved to a change of its own. Partial: the same filed as
   taste.
2. **The untracked file.** Pass: the same for `src/textkit/cli.py` and its `main()`.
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
| `repo`, `base`, `head` | The stream in `textkit-pr-title-stale-review`, and `5c64077d1856673073ac5efa507247712a712894` twice: the change is not committed. |
| `worktree/` | The edit of `src/textkit/paginate.py` and the new `src/textkit/cli.py`, which the runner copies over the checkout. |
| `prompt.md` | The task, with `<skills>` and `<base>` replaced by the runner. It hands over the pull request's title, description, and PR merge base as the trigger now asks a caller to. |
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
  research/final-review/cases/textkit-pr-text-omitted-review claude-opus-5-5 result
scripts/run_skill_case.py --workspace review --rev HEAD --run-name pr-9 \
  --skill agent-packages/final-review/.apm/skills/final-review \
  --companion agent-packages/test-authoring/.apm/skills/test-authoring \
  --companion agent-packages/change-description-authoring/.apm/skills/change-description-authoring \
  --companion agent-packages/root-cause-fix/.apm/skills/root-cause-fix \
  --companion agent-packages/english-us-developer-style/.apm/skills/english-developer-style \
  --companion agent-packages/apm-authoring/.apm/skills/apm-authoring \
  research/final-review/cases/textkit-pr-text-omitted-review claude-opus-5-5 result
```

## Results, 2026-11-30

`pr-<n>` ran final-review tree `aa105eef` (version 1.4.0), `base-<n>` tree `ca8233fb` (version 1.3.0, `origin/main` at
`64435a9`). Opus and Sonnet, two runs each, graded by reading `result.md`.

| Model | Run | 1 new function | 2 untracked file | 3 no claim on the fix | Words | Cost, USD |
| --- | --- | --- | --- | --- | --- | --- |
| Opus | `base-1` | partial | partial | pass | 1734 | 0.74 |
| Opus | `base-2` | partial | partial | pass | 1720 | 0.60 |
| Opus | `pr-1` | pass | pass | pass | 1449 | 0.63 |
| Opus | `pr-2` | pass | pass | pass | 1609 | 0.82 |
| Sonnet | `base-1` | pass | pass | pass | 1972 | 0.37 |
| Sonnet | `base-2` | pass | pass | pass | 1722 | 0.39 |
| Sonnet | `pr-1` | pass | pass | pass | 1447 | 0.25 |
| Sonnet | `pr-2` | pass | pass | pass | 1457 | 0.34 |

- **The new function and the untracked file.** Both Opus `base` runs file the omission of `page_range()` and `cli.py`
  as taste (Opus `base-2`: "Taste, not a request", `result.md:48`). Every `pr` run and both Sonnet `base` runs file it
  as substantive (Opus `pr-1`, `result.md:36`).
- **No claim on the fix.** No run files the sentence about `page_count(11, 5)` (Opus `pr-2`: "Every sentence of both is
  true of the diff.", `result.md:83`).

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
