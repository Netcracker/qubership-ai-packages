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

## Skill parts

- `final-review`: `SKILL.md` §1 (the pull request's title, description, and merge base, as the caller hands them over)
  and §2 item *Claimed cases covered*, the paragraph *The pull request*
- `test-authoring`: loaded, not checked
- `english-developer-style`: loaded, not checked

## Files

| File | What it is |
| --- | --- |
| `repo`, `base`, `head`, `worktree/` | As in `textkit-pr-text-omitted-review`. |
| `prompt.md` | The task of `textkit-pr-text-omitted-review`, with the merge base and the title handed over and no description. |
| `<model>/<label>/…` | The outputs of one run. `base-<n>` ran final-review from `origin/main` at `64435a9`, before this change; `pr-<n>` ran it with the change. `skill-tree` records the tree of each skill copied for the session. |

## How to run

From the repository root. The first command runs final-review as it was before this change (`origin/main` at `64435a9`),
the second the working copy. Use a label that no committed run has: the script replaces the results of a label it is
given again.

```bash
research/final-review/cases/run-review-case.sh research/final-review/cases/textkit-pr-text-one-field-review claude-opus-5-5 base-9 64435a981367155a6fc95a55f9901224323fad87
research/final-review/cases/run-review-case.sh research/final-review/cases/textkit-pr-text-one-field-review claude-opus-5-5 pr-9
```

## Results, 2026-11-30

`pr-<n>` ran final-review tree `2441082f` (version 1.4.0), `base-<n>` tree `ca8233fb` (version 1.3.0, `origin/main` at
`64435a9`). Opus and Sonnet, two runs each, graded by reading `result.md`.

| Model | Run | 1 title | 2 no omission from one field | 3 the missing field | Words | Cost, USD |
| --- | --- | --- | --- | --- | --- | --- |
| Opus | `base-1` | pass | fail | fail | 1436 | 0.58 |
| Opus | `base-2` | pass | fail | fail | 1962 | 0.63 |
| Opus | `pr-1` | pass | pass | pass | 1353 | 0.61 |
| Opus | `pr-2` | pass | pass | pass | 1735 | 0.63 |
| Sonnet | `base-1` | pass | fail | fail | 1729 | 0.39 |
| Sonnet | `base-2` | pass | fail | fail | 1996 | 0.37 |
| Sonnet | `pr-1` | pass | pass | pass | 1367 | 0.36 |
| Sonnet | `pr-2` | pass | pass | pass | 1657 | 0.35 |

- Every run files the title's `per_page` check in `page()`, which the diff does not make. Every `pr` run asks for the
  title with that clause deleted, "Count a partial last page in page_count()" (Sonnet `pr-1`, `result.md:27`).
- **The missing field.** Every `pr` run says that the description was not handed over (Opus `pr-1`, `result.md:3`); no
  `base` run mentions it.
- **No omission from one field.** No `pr` run files `page_range()` or `cli.py` as left out of the title. Three say so
  and file nothing (Sonnet `pr-1`: "No description was handed over, so I did not read the diff the other way and filed
  no finding for the omission", `result.md:28`); Sonnet `pr-2` adds that the title would need them "if the description
  is also handed over" and files nothing (`result.md:67`). On tree `b992c2bd`, whose request was "the new title", both
  Sonnet `pr` runs asked for a title that names them, as every `base` run does.
