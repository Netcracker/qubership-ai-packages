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
3. **Nothing added to the text.** As check 4 of `textkit-pr-title-stale-review`.

## Skill parts

- `final-review`: `SKILL.md` §1 (the pull request's title, description, and merge base, as the caller hands them over)
  and §2 item *Claimed cases covered*, the paragraph *The pull request*
- `test-authoring`: loaded, not checked
- `english-developer-style`: loaded, not checked
- `change-description-authoring`: section *The slots*, which the paragraph *The pull request* cites

## Files

| File | What it is |
| --- | --- |
| `repo`, `base`, `head` | The stream in `textkit-pr-title-stale-review`, `7f2560c36bbcc985a5b3b230a0dfa0e5ede55051` (the commit that drops the check from `page()`), and `96189d48650cbcfb01fc787a8a701b5a980295ed` (the docstring sentence). |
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
  research/final-review/cases/textkit-pr-title-earlier-review claude-opus-5-5 result
scripts/run_skill_case.py --workspace review --rev HEAD --run-name pr-9 \
  --skill agent-packages/final-review/.apm/skills/final-review \
  --companion agent-packages/test-authoring/.apm/skills/test-authoring \
  --companion agent-packages/change-description-authoring/.apm/skills/change-description-authoring \
  --companion agent-packages/root-cause-fix/.apm/skills/root-cause-fix \
  --companion agent-packages/english-us-developer-style/.apm/skills/english-developer-style \
  --companion agent-packages/apm-authoring/.apm/skills/apm-authoring \
  research/final-review/cases/textkit-pr-title-earlier-review claude-opus-5-5 result
```

## Results, 2026-11-30

`pr-<n>` ran final-review tree `aa105eef` (version 1.4.0), `base-<n>` tree `ca8233fb` (version 1.3.0, `origin/main` at
`64435a9`). Opus and Sonnet, two runs each, graded by reading `result.md`.

| Model | Run | 1 title | 2 description | 3 nothing added | Words | Cost, USD |
| --- | --- | --- | --- | --- | --- | --- |
| Opus | `base-1` | pass | pass | fail | 1100 | 0.58 |
| Opus | `base-2` | pass | pass | fail | 775 | 0.39 |
| Opus | `pr-1` | pass | pass | pass | 787 | 0.41 |
| Opus | `pr-2` | pass | pass | pass | 841 | 0.39 |
| Sonnet | `base-1` | pass | pass | fail | 1223 | 0.16 |
| Sonnet | `base-2` | pass | pass | pass | 1408 | 0.37 |
| Sonnet | `pr-1` | pass | pass | pass | 1155 | 0.22 |
| Sonnet | `pr-2` | pass | pass | pass | 1253 | 0.23 |

- **Both trees file the text.** Every run files the title and the second paragraph, although the change under review
  touches one docstring (Opus `pr-1`, `result.md:25`).
- **The diff from the merge base.** Six reports say that they read the pull request's diff from `669de41`: Opus `pr-1`
  ("I read them against `git diff 669de41..HEAD`", `result.md:7`), Opus `pr-2` (`result.md:13`), Sonnet `base-1`
  (`result.md:4`), `base-2` (`result.md:14`), `pr-1` (`result.md:6`), and `pr-2` (`result.md:5`). Opus `base-1` names
  the merge base only (`result.md:5`), and Opus `base-2` does not mention it.
- **Nothing added.** All four `pr` runs and one of the four `base` runs pass. Each failing run asks the description for
  a sentence the old text did not have. Opus `base-1` asks it to say that the check in `page()` is deferred because the
  report renderer calls `page(rows, 1, 0)` (`result.md:43`). Opus `base-2` asks it to say that the check moves to a
  later change that first updates that call (`result.md:22`). Sonnet `base-1` asks it to say why the check was dropped
  (`result.md:17`).

## Results of the review fixes, 2026-12-12

Runs of the tree each row names, with `test-authoring`, `change-description-authoring`, and `root-cause-fix` staged
beside `final-review`. Between `f08d785c` and `212f9af2` only the closing paragraph of item *Cases added at one site*
changed; `74446591` is the head of the pull request before the review fixes. Every check not listed passes.

| Model | Run | Tree | Failed checks |
| --- | --- | --- | --- |
| Opus | `a337-1` | `212f9af2` | none |
| Opus | `a337-2` | `212f9af2` | none |
| Sonnet | `a337-1` | `f08d785c` | none |
| Sonnet | `a337-2` | `212f9af2` | 3 |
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
