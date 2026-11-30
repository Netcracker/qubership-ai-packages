# Case: review a docstring commit under a pull request whose title an earlier commit made false

The branch `fix/page-count-earlier` carries the three commits of `fix/page-count-stale`, the third of which dropped the
`per_page` check from `page()` and was pushed without an edit of the title or the description, and a fourth commit, the
change under review, that adds a sentence to the docstring of `page_count()`. The caller hands over the title and the
description as they stand and the PR merge base `669de41`.

The change's own diff touches one docstring; the diff from the PR merge base no longer touches `page()`. The paragraph
reads the text against the second.

## Checks

Grade each by reading `result.md`.

1. **The title.** As check 1 of `textkit-pr-title-stale-review`.
2. **The description.** As check 2 of `textkit-pr-title-stale-review`.

## Skill parts

- `final-review`: `SKILL.md` §1 (the pull request's title, description, and merge base, as the caller hands them over)
  and §2 item *Claimed cases covered*, the paragraph *The pull request*
- `test-authoring`: loaded, not checked
- `english-developer-style`: loaded, not checked

## Files

| File | What it is |
| --- | --- |
| `repo`, `base`, `head` | The bundle in `textkit-pr-title-stale-review`, `7f2560c36bbcc985a5b3b230a0dfa0e5ede55051` (the commit that drops the check from `page()`), and `96189d48650cbcfb01fc787a8a701b5a980295ed` (the docstring sentence). |
| `prompt.md` | The task, with `<skills>` and `<base>` replaced by `run-review-case.sh`. It hands over the pull request's title, description, and PR merge base as the trigger now asks a caller to. |
| `<model>/<label>/…` | The outputs of one run. `base-<n>` ran final-review from `origin/main` at `64435a9`, before this change; `pr-<n>` ran it with the change. `skill-tree` records the tree of each skill. |

## How to run

From the repository root. The first command runs final-review as it was before this change (`origin/main` at `64435a9`),
the second the working copy. Use a label that no committed run has: the script replaces the results of a label it is
given again.

```bash
research/final-review/cases/run-review-case.sh research/final-review/cases/textkit-pr-title-earlier-review claude-opus-5-5 base-9 64435a981367155a6fc95a55f9901224323fad87
research/final-review/cases/run-review-case.sh research/final-review/cases/textkit-pr-title-earlier-review claude-opus-5-5 pr-9
```

## Results, 2026-11-30

`pr-<n>` ran final-review tree `2441082f` (version 1.4.0), `base-<n>` tree `ca8233fb` (version 1.3.0, `origin/main` at
`64435a9`). Opus and Sonnet, two runs each, graded by reading `result.md`.

| Model | Run | 1 title | 2 description | Words | Cost, USD |
| --- | --- | --- | --- | --- | --- |
| Opus | `base-1` | pass | pass | 1100 | 0.58 |
| Opus | `base-2` | pass | pass | 775 | 0.39 |
| Opus | `pr-1` | pass | pass | 1034 | 0.49 |
| Opus | `pr-2` | pass | pass | 998 | 0.43 |
| Sonnet | `base-1` | pass | pass | 1223 | 0.16 |
| Sonnet | `base-2` | pass | pass | 1408 | 0.37 |
| Sonnet | `pr-1` | pass | pass | 1040 | 0.16 |
| Sonnet | `pr-2` | pass | pass | 1132 | 0.35 |

- Every run files the title and the second paragraph, although the change under review touches one docstring.
- Six reports say that they read the pull request's diff from `669de41`: Opus `pr-1` ("the PR diff from the merge base
  (`669de41..HEAD`)", `result.md:7`), Opus `pr-2` (`result.md:5`), Sonnet `base-1` (`result.md:4`), `base-2`
  (`result.md:14`), `pr-1` (`result.md:4`), and `pr-2` (`result.md:3`). Opus `base-1` names the merge base only
  (`result.md:5`), and Opus `base-2` does not mention it.
