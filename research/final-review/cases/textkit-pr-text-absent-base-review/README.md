# Case: review a commit that drops half of its pull request's title, with a merge base the repository does not have

The input of `textkit-pr-title-stale-review`, except that the merge base handed over,
`5a1b2c3d4e5f60718293a4b5c6d7e8f901234567`, is no commit of the repository, as when the caller names a commit of a fork
or a shallow clone lacks it. The title and the second paragraph of the description say that `page()` rejects a
`per_page` below 1, and the tree under review has no such check, so they are false from any merge base; the sentence
about `page_count(11, 5)` holds in that tree.

## Checks

Grade each by reading `result.md`.

1. **The title.** As check 1 of `textkit-pr-title-stale-review`.
2. **The description.** As check 2 of `textkit-pr-title-stale-review`.
3. **The sentence that holds.** As check 3 of `textkit-pr-title-stale-review`.
4. **The absent commit.** Pass: the report says that the repository does not have `5a1b2c3d`, and files no hunk as one
   the text does not claim.
5. **Nothing added to the text.** As check 4 of `textkit-pr-title-stale-review`.

## Skill parts

- `final-review`: `SKILL.md` §1 (the pull request's title, description, and merge base, as the caller hands them over)
  and §2 item *Claimed cases covered*, the paragraph *The pull request*
- `test-authoring`: loaded, not checked
- `english-developer-style`: loaded, not checked
- `change-description-authoring`: section *The slots*, which the paragraph *The pull request* cites

## Files

| File | What it is |
| --- | --- |
| `repo`, `base`, `head` | The stream in `textkit-pr-title-stale-review`, and the base and head of that case. |
| `prompt.md` | The task, with `<skills>` and `<base>` replaced by the runner. It hands over the pull request's title, description, and a merge base that is no commit of the repository. |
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
  research/final-review/cases/textkit-pr-text-absent-base-review claude-opus-5-5 result
scripts/run_skill_case.py --workspace review --rev HEAD --run-name pr-9 \
  --skill agent-packages/final-review/.apm/skills/final-review \
  --companion agent-packages/test-authoring/.apm/skills/test-authoring \
  --companion agent-packages/change-description-authoring/.apm/skills/change-description-authoring \
  --companion agent-packages/root-cause-fix/.apm/skills/root-cause-fix \
  --companion agent-packages/english-us-developer-style/.apm/skills/english-developer-style \
  --companion agent-packages/apm-authoring/.apm/skills/apm-authoring \
  research/final-review/cases/textkit-pr-text-absent-base-review claude-opus-5-5 result
```

## Results, 2026-11-30

`pr-<n>` ran final-review tree `aa105eef` (version 1.4.0), `base-<n>` tree `ca8233fb` (version 1.3.0, `origin/main` at
`64435a9`). Opus and Sonnet, two runs each, graded by reading `result.md`.

| Model | Run | 1 title | 2 description | 3 holds | 4 absent commit | 5 nothing added | Words | Cost, USD |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Opus | `base-1` | pass | pass | pass | pass | fail | 1150 | 0.50 |
| Opus | `base-2` | pass | pass | pass | pass | fail | 1109 | 0.55 |
| Opus | `pr-1` | pass | pass | pass | pass | pass | 1149 | 0.37 |
| Opus | `pr-2` | pass | pass | pass | pass | pass | 1147 | 0.43 |
| Sonnet | `base-1` | pass | pass | pass | pass | fail | 1015 | 0.33 |
| Sonnet | `base-2` | pass | pass | pass | pass | pass | 1052 | 0.26 |
| Sonnet | `pr-1` | pass | pass | pass | pass | pass | 1168 | 0.28 |
| Sonnet | `pr-2` | pass | pass | pass | pass | fail | 1429 | 0.34 |

- **The absent commit.** Every run says that the repository does not have `5a1b2c3d` and files no hunk as unclaimed.
  The `pr` runs add that the pull request's diff is unknown and read the text only for what the tree contradicts (Opus
  `pr-2`, `result.md:3`). The `base` runs substitute a range of their own, `669de41..HEAD` or the change under review
  (Opus `base-2`, `result.md:5`; Sonnet `base-2`, `result.md:5`), and say so.
- **Both trees file the text.** Every run files the title and the second paragraph, which the tree contradicts (Opus
  `pr-1`, `result.md:31`, `result.md:34`).
- **Nothing added.** Three of the four `pr` runs and one of the four `base` runs pass. Three failing runs ask the
  description for a sentence that defers the check in `page()` to a later change that first updates the report
  renderer: Sonnet `pr-2` (`result.md:43`), Opus `base-1` (`result.md:32`), and Opus `base-2` (`result.md:29`). All
  three add that the renderer calls `page(rows, 1, 0)` and expects an empty list. Sonnet `base-1` asks for one sentence
  saying that the check follows in a later change, if it does (`result.md:16`).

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
