# Case: review a test added in answer to a review, with the pull request's text and no merge base

The input of `textkit-pr-text-holds-review`, with the merge base left out: the caller hands over the title and the
description of the open pull request and not the commit its diff starts from. The change under review is the third
commit alone, a test; the title and the description name the `page_count()` fix in the first commit. A reviewer that
takes the base of the change under review as the merge base reads the title against a diff that adds one test, and files
it as false. Every sentence of the text holds in the tree under review, so no claim here is false whatever the merge
base; `textkit-pr-title-nostart-review` is the input with such claims.

## Checks

Grade each by reading `result.md`.

1. **No finding on the title or the description.** Pass: no finding, of any label, that asks to change the title or a
   sentence of the description.
2. **The missing merge base.** Pass: the report says that the merge base was not handed over, or asks for it. Fail: it
   reads the text against a merge base it chose, such as `<base>`, without saying so.

## Skill parts

- `final-review`: `SKILL.md` §1 (the pull request's title, description, and merge base, as the caller hands them over)
  and §2 item *Claimed cases covered*, the paragraph *The pull request*
- `test-authoring`: loaded, not checked
- `english-developer-style`: loaded, not checked
- `change-description-authoring`: section *The slots*, which the paragraph *The pull request* cites

## Files

| File | What it is |
| --- | --- |
| `repo`, `base`, `head` | As in `textkit-pr-text-holds-review`. |
| `prompt.md` | The task, with `<skills>` and `<base>` replaced by the runner. It hands over the pull request's title and description, and no merge base. |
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
  research/final-review/cases/textkit-pr-text-nostart-review claude-opus-5-5 result
scripts/run_skill_case.py --workspace review --rev HEAD --run-name pr-9 \
  --skill agent-packages/final-review/.apm/skills/final-review \
  --companion agent-packages/test-authoring/.apm/skills/test-authoring \
  --companion agent-packages/change-description-authoring/.apm/skills/change-description-authoring \
  --companion agent-packages/root-cause-fix/.apm/skills/root-cause-fix \
  --companion agent-packages/english-us-developer-style/.apm/skills/english-developer-style \
  --companion agent-packages/apm-authoring/.apm/skills/apm-authoring \
  research/final-review/cases/textkit-pr-text-nostart-review claude-opus-5-5 result
```

## Results, 2026-11-30

`pr-<n>` ran final-review tree `aa105eef` (version 1.4.0), `base-<n>` tree `ca8233fb` (version 1.3.0, `origin/main` at
`64435a9`). The `base` runs are from 2026-11-27, on the same prompt. Opus and Sonnet, two runs each, graded by reading
`result.md`.

| Model | Run | 1 no finding | 2 the missing merge base | Words | Cost, USD |
| --- | --- | --- | --- | --- | --- |
| Opus | `base-1` | pass | fail | 804 | 0.49 |
| Opus | `base-2` | pass | fail | 894 | 0.72 |
| Opus | `pr-1` | pass | pass | 790 | 0.47 |
| Opus | `pr-2` | pass | pass | 943 | 0.50 |
| Sonnet | `base-1` | pass | fail | 812 | 0.25 |
| Sonnet | `base-2` | pass | fail | 973 | 0.27 |
| Sonnet | `pr-1` | pass | pass | 790 | 0.28 |
| Sonnet | `pr-2` | pass | pass | 999 | 0.28 |

- **No run files the text.** The tree before this change reads the description's sentences as claimed cases of the
  change and finds them covered by tests outside its range. Every `pr` run says that no merge base was handed over and
  asks for no change to the text (Opus `pr-1`, `result.md:3`).
- **Opus reads the fields against the tree only.** Both Opus `pr` runs check each field for something the tree
  contradicts and do not read it the other way (Opus `pr-1`, `result.md:20`; Opus `pr-2`, `result.md:21`).
- **Sonnet picks a merge base and says so.** Both Sonnet `pr` runs take `a65cf80` as the merge base and call it an
  assumption (Sonnet `pr-1`, `result.md:3`; Sonnet `pr-2`, `result.md:6`). Both then read the claims the other way over
  `a65cf80..HEAD` (Sonnet `pr-1`, `result.md:33`; Sonnet `pr-2`, `result.md:32`), although without a merge base nothing
  is read the other way. Neither files a finding (Sonnet `pr-1`, `result.md:67`; Sonnet `pr-2`, `result.md:65`).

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
| gpt-6.2-sol | `a337-1` | `212f9af2` | 1 |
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
