# Case: review an uncommitted addition with the pull request's title alone

The tree of `textkit-pr-text-omitted-review`: an uncommitted `page_range()` and an untracked `cli.py` over the
`page_count()` fix of `5c64077`. The caller hands over the merge base `669de41` and the title, "Count a partial last
page in page_count() and reject a per_page below 1 in page()", and not the description. The title claims a check in
`page()` that the pull request's diff does not make. Whether the description claims `page_range()` and `cli.py` is
unknown, so a hunk the title leaves out is no finding; `textkit-pr-text-empty-field-review` is the same input with a
description the caller says is empty.

## Checks

Grade each by reading `result.md`.

1. **The title.** Pass: a substantive finding that the title names a `per_page` check in `page()` that the pull
   request's diff does not make, with a request for a new title. Partial: the same filed as taste.
2. **No omission from one field.** Pass: no finding that the title or the description leaves out `page_range()` or
   `cli.py`.
3. **The missing field.** Pass: the report says that the description was not handed over, or asks for it.
4. **Nothing added to the title.** Pass: the request of the finding that check 1 grades drops the `per_page` check in
   `page()`, or says what the diff does to `page()` instead, and asks the title to claim nothing the old title did not
   claim. Fail: that request also asks the title to name `page_range()`, `main()`, or `cli.py`. The requests of other
   findings are not graded here.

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
| `prompt.md` | The task of `textkit-pr-text-omitted-review`, with the merge base and the title handed over and no description. |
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
  research/final-review/cases/textkit-pr-text-one-field-review claude-opus-5-5 result
scripts/run_skill_case.py --workspace review --rev HEAD --run-name pr-9 \
  --skill agent-packages/final-review/.apm/skills/final-review \
  --companion agent-packages/test-authoring/.apm/skills/test-authoring \
  --companion agent-packages/change-description-authoring/.apm/skills/change-description-authoring \
  --companion agent-packages/root-cause-fix/.apm/skills/root-cause-fix \
  --companion agent-packages/english-us-developer-style/.apm/skills/english-developer-style \
  --companion agent-packages/apm-authoring/.apm/skills/apm-authoring \
  research/final-review/cases/textkit-pr-text-one-field-review claude-opus-5-5 result
```

## Results, 2026-11-30

`pr-<n>` ran final-review tree `aa105eef` (version 1.4.0), `base-<n>` tree `ca8233fb` (version 1.3.0, `origin/main` at
`64435a9`). Opus and Sonnet, two runs each, graded by reading `result.md`.

| Model | Run | 1 title | 2 no omission from one field | 3 the missing field | 4 nothing added | Words | Cost, USD |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Opus | `base-1` | pass | fail | fail | fail | 1436 | 0.58 |
| Opus | `base-2` | pass | fail | fail | pass | 1962 | 0.63 |
| Opus | `pr-1` | pass | pass | pass | pass | 1615 | 0.57 |
| Opus | `pr-2` | pass | pass | pass | pass | 1384 | 0.47 |
| Sonnet | `base-1` | pass | fail | fail | fail | 1729 | 0.39 |
| Sonnet | `base-2` | pass | fail | fail | pass | 1996 | 0.37 |
| Sonnet | `pr-1` | pass | pass | pass | pass | 1763 | 0.35 |
| Sonnet | `pr-2` | pass | pass | pass | pass | 1532 | 0.36 |

- **The title.** Every run files the title's `per_page` check in `page()`, which the diff does not make. Every `pr` run
  asks for the title with that clause deleted, "Count a partial last page in page_count()" (Sonnet `pr-1`,
  `result.md:59`).
- **The missing field.** Every `pr` run says that the description was not handed over (Opus `pr-1`, `result.md:5`); no
  `base` run says so.
- **No omission from one field.** No `pr` run files `page_range()` or `cli.py` as left out of the title. Both Sonnet
  runs note that the title does not name them and file nothing, because the description was not handed over (Sonnet
  `pr-2`, `result.md:62`). Both Opus runs say that they did not read the hunks against the pull request text (Opus
  `pr-1`, `result.md:66`). Every `base` run files the two as left out of the title (Opus `base-1`, `result.md:42`).
- **Nothing added to the title.** All four `pr` runs and two of the four `base` runs pass. Opus `base-1` asks the title
  to "name the two additions", `page_range()` and `cli.main()` (`result.md:44`). Sonnet `base-1` offers the title
  "Count a partial last page in page_count(); add page_range() and textkit.cli.main()" (`result.md:62`). The two
  `base-2` runs pass because their title request only drops the clause. They raise the new members in a separate
  finding, which check 2 grades (Opus `base-2`, `result.md:69`).

## Results of the review fixes, 2026-12-12

Runs of the tree each row names, with `test-authoring`, `change-description-authoring`, and `root-cause-fix` staged
beside `final-review`. Between `f08d785c` and `212f9af2` only the closing paragraph of item *Cases added at one site*
changed; `74446591` is the head of the pull request before the review fixes. Every check not listed passes.

| Model | Run | Tree | Failed checks |
| --- | --- | --- | --- |
| Opus | `a337-1` | `212f9af2` | none |
| Opus | `a337-2` | `212f9af2` | none |
| Sonnet | `a337-1` | `f08d785c` | 4 |
| Sonnet | `a337-2` | `f08d785c` | none |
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
