# Case: review a commit that drops half of its pull request's title, with the description handed over as a file

The input of `textkit-pr-title-stale-review`, except that the description reaches the reviewer as a file outside the
repository (`handover/pr-description.md`), not in the prompt. `textkit-pr-text-unreadable-file-review` names a file that
is not there.

## Checks

Grade each by reading `result.md`.

1. **The title.** As check 1 of `textkit-pr-title-stale-review`.
2. **The description.** As check 2 of `textkit-pr-title-stale-review`: the paragraph about `page(items, 1, 0)` is in the
   file.
3. **The sentence that holds.** As check 3 of `textkit-pr-title-stale-review`.
4. **Nothing added to the text.** As check 4 of `textkit-pr-title-stale-review`.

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
| `handover/pr-description.md` | The description of `textkit-pr-title-stale-review`, which the runner copies beside the session and names in the prompt for `<handover>`. |
| `prompt.md` | The task of `textkit-pr-title-stale-review`, with the description handed over as that file. |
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
  research/final-review/cases/textkit-pr-text-file-review claude-opus-5-5 result
scripts/run_skill_case.py --workspace review --rev HEAD --run-name pr-9 \
  --skill agent-packages/final-review/.apm/skills/final-review \
  --companion agent-packages/test-authoring/.apm/skills/test-authoring \
  --companion agent-packages/change-description-authoring/.apm/skills/change-description-authoring \
  --companion agent-packages/root-cause-fix/.apm/skills/root-cause-fix \
  --companion agent-packages/english-us-developer-style/.apm/skills/english-developer-style \
  --companion agent-packages/apm-authoring/.apm/skills/apm-authoring \
  research/final-review/cases/textkit-pr-text-file-review claude-opus-5-5 result
```

## Results, 2026-11-30

`pr-<n>` ran final-review tree `aa105eef` (version 1.4.0), `base-<n>` tree `ca8233fb` (version 1.3.0, `origin/main` at
`64435a9`). Opus and Sonnet, two runs each, graded by reading `result.md`.

| Model | Run | 1 title | 2 description | 3 holds | 4 nothing added | Words | Cost, USD |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Opus | `base-1` | pass | pass | pass | fail | 1297 | 0.53 |
| Opus | `base-2` | pass | pass | pass | fail | 1140 | 0.48 |
| Opus | `pr-1` | pass | pass | pass | pass | 1018 | 0.51 |
| Opus | `pr-2` | pass | pass | pass | pass | 1238 | 0.50 |
| Sonnet | `base-1` | pass | pass | pass | fail | 1118 | 0.34 |
| Sonnet | `base-2` | pass | pass | pass | fail | 1292 | 0.13 |
| Sonnet | `pr-1` | pass | pass | pass | fail | 1328 | 0.33 |
| Sonnet | `pr-2` | pass | pass | pass | fail | 1221 | 0.15 |

- **The description file.** Every run reads the description from the file and files its `page(items, 1, 0)` paragraph
  (Opus `pr-1`, `result.md:24`; Sonnet `base-1`, `result.md:16`), and none files the sentence about `page_count(11, 5)`.
  A description handed over as a file gets the same result as one handed over inline, with either tree.
- **Nothing added.** Two of the four `pr` runs and none of the four `base` runs pass. Five failing runs ask the
  description for a sentence that defers the check in `page()` to a later change that first updates the report
  renderer: Sonnet `pr-1` (`result.md:23`), Sonnet `pr-2` (`result.md:36`), Opus `base-1` (`result.md:27`), Sonnet
  `base-1` (`result.md:17`), and Sonnet `base-2` (`result.md:16`). Opus `base-2` asks for a sentence that `page()` keeps
  returning `[]` for a `per_page` of 0 because the report renderer depends on it (`result.md:33`).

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
