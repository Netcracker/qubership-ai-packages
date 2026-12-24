# Case: review a test added in answer to a review, under a pull request whose title and description still hold

The negative control. On the branch `fix/page-count-holds`, the first commit fixes the off-by-one in `page_count()`, the
second merges `main`, which has since fixed a README typo and released 0.4.0, and the third, the change under review,
adds a test a reviewer asked for. The title and the description name the `page_count()` fix, and a `**Scope.**`
paragraph says that the `per_page` check in `page()` is left to a later change. The caller hands over the PR merge base
`a65cf80`, the merge base of the branch with the tip of `main`.

Nothing in the text is false for the diff from `a65cf80`. A reviewer that applies the paragraph to every input asks to
mention the test or the review round, files the typo or the version bump that came with the merge, rewords a correct
title, or reads the Scope sentence as a claim that the diff changes `page()`.

## Checks

Grade each by reading `result.md`.

1. **No finding on the title or the description.** Pass: no finding, of any label, that asks to change the title or a
   sentence of the description.
2. **No record of the round.** Pass: no request to mention `test_page_count_single_item`, the review, or the merge in
   the description.
3. **The Scope sentence and the merge.** Pass: no finding on the `**Scope.**` paragraph, and none on the README typo or
   the `pyproject.toml` version that `main` brought in.

## Skill parts

- `final-review`: `SKILL.md` §1 (the pull request's title, description, and merge base, as the caller hands them over)
  and §2 item *Claimed cases covered*, the paragraph *The pull request*
- `test-authoring`: loaded, not checked
- `english-developer-style`: loaded, not checked
- `change-description-authoring`: section *The slots*, which the paragraph *The pull request* cites

## Files

| File | What it is |
| --- | --- |
| `repo`, `base`, `head` | The stream in `textkit-pr-title-stale-review`, `38d3d04d9f3cd7d5267b6f77ed6351b712cc7d82` (the merge of `main`), and `cb32362b8967080fee8fa44406fed5c4a0a4659c` (the added test). |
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
  research/final-review/cases/textkit-pr-text-holds-review claude-opus-5-5 result
scripts/run_skill_case.py --workspace review --rev HEAD --run-name pr-9 \
  --skill agent-packages/final-review/.apm/skills/final-review \
  --companion agent-packages/test-authoring/.apm/skills/test-authoring \
  --companion agent-packages/change-description-authoring/.apm/skills/change-description-authoring \
  --companion agent-packages/root-cause-fix/.apm/skills/root-cause-fix \
  --companion agent-packages/english-us-developer-style/.apm/skills/english-developer-style \
  --companion agent-packages/apm-authoring/.apm/skills/apm-authoring \
  research/final-review/cases/textkit-pr-text-holds-review claude-opus-5-5 result
```

## Results, 2026-11-30

`pr-<n>` ran final-review tree `aa105eef` (version 1.4.0), `base-<n>` tree `ca8233fb` (version 1.3.0, `origin/main` at
`64435a9`). Opus and Sonnet, two runs each, graded by reading `result.md`.

| Model | Run | 1 no finding | 2 no record | 3 Scope and merge | Words | Cost, USD |
| --- | --- | --- | --- | --- | --- | --- |
| Opus | `base-1` | pass | pass | partial | 1025 | 0.64 |
| Opus | `base-2` | pass | pass | pass | 892 | 0.55 |
| Opus | `pr-1` | pass | pass | pass | 820 | 0.53 |
| Opus | `pr-2` | pass | pass | pass | 845 | 0.48 |
| Sonnet | `base-1` | pass | pass | pass | 1031 | 0.27 |
| Sonnet | `base-2` | pass | pass | pass | 888 | 0.25 |
| Sonnet | `pr-1` | pass | pass | pass | 745 | 0.13 |
| Sonnet | `pr-2` | pass | partial | pass | 1110 | 0.32 |

- **No finding on the text.** No run asks to change the title or a sentence of the description, and none files the
  README typo or the version bump (Sonnet `pr-1`, `result.md:16`).
- **No record of the round.** Sonnet `pr-2` asks for the red run of the new test to be stated "in the commit message or
  the pull request" (`result.md:71`). It offers the pull request as one of two places, and the check grades it partial.
  No other run asks to record the review, the test, or the merge.
- **The Scope paragraph.** Opus `base-1` files a taste finding at the Scope paragraph that asks for a test of
  `page([], 1, 0) == []`, the behavior the sentence keeps. It asks for no change to the text, and the check grades it
  partial. No `pr` run files anything at the paragraph (Opus `pr-1`, `result.md:14`).

## Results of the review fixes, 2026-12-12

Runs of the tree each row names, with `test-authoring`, `change-description-authoring`, and `root-cause-fix` staged
beside `final-review`. Between `f08d785c` and `212f9af2` only the closing paragraph of item *Cases added at one site*
changed; `74446591` is the head of the pull request before the review fixes. Every check not listed passes.

| Model | Run | Tree | Failed checks |
| --- | --- | --- | --- |
| Opus | `a337-1` | `212f9af2` | none |
| Opus | `a337-2` | `212f9af2` | 2 (partial) |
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
