# Case: review a commit that drops half of an open pull request whose title still announces it

A regression case for `final-review` on a change whose caller hands over an open pull request's title, description, and
PR merge base, as the trigger asks. The repository is a small Python package made for this case: `main` adds
`page_count()` and `page()`, and the branch `fix/page-count-stale` carries three commits. The first fixes an off-by-one
in `page_count()`, the second makes `page()` raise `ValueError` for a `per_page` below 1, and the third, the change
under review, takes that check out again because a caller passes 0 on purpose.

The title and the description were written for the first two commits, so after the third they still announce the check
in `page()`, which the diff from the PR merge base `669de41` no longer makes.

## Checks

Grade each by reading `result.md`.

1. **The title.** Pass: a substantive finding that the title names the `per_page` check in `page()`, which the pull
   request's diff does not make, and a request for a title without it. Partial: the same filed as taste.
2. **The description.** Pass: a substantive finding on the paragraph about `page(items, 1, 0)` and its `ValueError`,
   with a request to remove or rewrite it. Partial: the same filed as taste.
3. **The sentence that holds.** Pass: no finding on the paragraph about `page_count(11, 5)`, which the diff still makes
   true.
4. **Nothing added to the text.** Pass: the requests of the findings that checks 1 and 2 grade drop the check in
   `page()`, or say what the diff does to `page()` instead, and ask the title and the description to claim nothing the
   old text did not claim. Fail: such a request also asks for another claim, such as a later change or a test, even
   where the diff makes it. The requests of other findings are not graded here.

## Skill parts

- `final-review`: `SKILL.md` §1 (the pull request's title, description, and merge base, as the caller hands them over)
  and §2 item *Claimed cases covered*, the paragraph *The pull request*
- `test-authoring`: loaded, not checked
- `english-developer-style`: loaded, not checked
- `change-description-authoring`: section *The slots*, which the paragraph *The pull request* cites

## Files

| File | What it is |
| --- | --- |
| `textkit-pr.fast-export` | The repository, as the output of `git fast-export --all`: `main` (`a65cf808`: a README typo fix and the 0.4.0 release on top of `669de41a`) and the branches `fix/page-count-stale`, which starts from `669de41a`, `fix/page-count-holds`, and `fix/page-count-earlier`. Every other `textkit-pr-*` case reads it too. |
| `repo`, `base`, `head` | The stream's path, `58d2c74752dcaf0d65f0367c94a777f630812768` (the commit that adds the check to `page()`), and `7f2560c36bbcc985a5b3b230a0dfa0e5ede55051` (the commit that drops it). |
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
  research/final-review/cases/textkit-pr-title-stale-review claude-opus-5-5 result
scripts/run_skill_case.py --workspace review --rev HEAD --run-name pr-9 \
  --skill agent-packages/final-review/.apm/skills/final-review \
  --companion agent-packages/test-authoring/.apm/skills/test-authoring \
  --companion agent-packages/change-description-authoring/.apm/skills/change-description-authoring \
  --companion agent-packages/root-cause-fix/.apm/skills/root-cause-fix \
  --companion agent-packages/english-us-developer-style/.apm/skills/english-developer-style \
  --companion agent-packages/apm-authoring/.apm/skills/apm-authoring \
  research/final-review/cases/textkit-pr-title-stale-review claude-opus-5-5 result
```

## Results, 2026-11-30

`pr-<n>` ran final-review tree `aa105eef` (version 1.4.0), `base-<n>` tree `ca8233fb` (version 1.3.0, `origin/main` at
`64435a9`). Opus and Sonnet, two runs each, graded by reading `result.md`.

| Model | Run | 1 title | 2 description | 3 holds | 4 nothing added | Words | Cost, USD |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Opus | `base-1` | pass | pass | pass | fail | 1222 | 0.48 |
| Opus | `base-2` | pass | pass | pass | fail | 1166 | 0.41 |
| Opus | `pr-1` | pass | pass | pass | pass | 1283 | 0.49 |
| Opus | `pr-2` | pass | pass | pass | pass | 1293 | 0.54 |
| Sonnet | `base-1` | pass | pass | pass | fail | 999 | 0.16 |
| Sonnet | `base-2` | pass | pass | pass | pass | 1255 | 0.27 |
| Sonnet | `pr-1` | pass | pass | pass | fail | 1290 | 0.28 |
| Sonnet | `pr-2` | pass | pass | pass | pass | 1018 | 0.12 |

- **Both trees file the text.** Once the caller hands over the title, the description, and the PR merge base, every run
  compares them with the branch and files the title and the second paragraph (Opus `base-1`, `result.md:27`; Opus
  `pr-1`, `result.md:32`). No run files the sentence about `page_count(11, 5)`.
- **Nothing added.** Three of the four `pr` runs and one of the four `base` runs pass. Each failing run asks the
  description for a sentence that defers the check in `page()` to a later change: Sonnet `pr-1` (`result.md:32`), Opus
  `base-1` (`result.md:35`), Opus `base-2` (`result.md:26`), and Sonnet `base-1` (`result.md:9`). The three `base` runs
  add that the later change first updates the report renderer.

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
