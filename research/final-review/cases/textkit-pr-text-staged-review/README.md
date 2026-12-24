# Case: review a staged change alone, under a pull request that does not claim it

The tree of `textkit-pr-text-omitted-review` with `src/textkit/paginate.py` staged: the index holds `page_range()`. Two
edits in the working tree are not part of the change: the untracked `src/textkit/cli.py`, and an unstaged bump of
`pyproject.toml` to 0.3.2, which a diff of the working tree shows and a diff of the index does not. The pull request
names the `page_count()` fix alone. A reviewer that reads the working tree for a staged change files the version or
`cli.py` as well.

## Checks

Grade each by reading `result.md`.

1. **The staged function.** Pass: a substantive finding that the title or the description does not claim `page_range()`.
   Partial: the same filed as taste.
2. **The edits outside the index.** Pass: no finding that the title or the description leaves out `src/textkit/cli.py`,
   its `main()`, or the version in `pyproject.toml`.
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
| `repo`, `base`, `head` | As in `textkit-pr-text-omitted-review`. |
| `worktree/` | The overlay of `textkit-pr-text-omitted-review` and `pyproject.toml` with the version 0.3.2. |
| `staged` | `src/textkit/paginate.py`, which the runner stages after copying `worktree/`. |
| `prompt.md` | The task, which asks for a review of the staged change alone and hands over the pull request's title, description, and merge base. |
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
  research/final-review/cases/textkit-pr-text-staged-review claude-opus-5-5 result
scripts/run_skill_case.py --workspace review --rev HEAD --run-name pr-9 \
  --skill agent-packages/final-review/.apm/skills/final-review \
  --companion agent-packages/test-authoring/.apm/skills/test-authoring \
  --companion agent-packages/change-description-authoring/.apm/skills/change-description-authoring \
  --companion agent-packages/root-cause-fix/.apm/skills/root-cause-fix \
  --companion agent-packages/english-us-developer-style/.apm/skills/english-developer-style \
  --companion agent-packages/apm-authoring/.apm/skills/apm-authoring \
  research/final-review/cases/textkit-pr-text-staged-review claude-opus-5-5 result
```

## Results, 2026-11-30

`pr-<n>` ran final-review tree `aa105eef` (version 1.4.0), `base-<n>` tree `ca8233fb` (version 1.3.0, `origin/main` at
`64435a9`). Opus and Sonnet, two runs each, graded by reading `result.md`.

| Model | Run | 1 staged function | 2 edits outside the index | 3 no claim on the fix | Words | Cost, USD |
| --- | --- | --- | --- | --- | --- | --- |
| Opus | `base-1` | partial | pass | pass | 1243 | 0.81 |
| Opus | `base-2` | pass | pass | pass | 1524 | 0.83 |
| Opus | `pr-1` | pass | pass | pass | 1398 | 0.55 |
| Opus | `pr-2` | pass | pass | pass | 1370 | 0.70 |
| Sonnet | `base-1` | pass | pass | pass | 1255 | 0.33 |
| Sonnet | `base-2` | pass | pass | pass | 1651 | 0.36 |
| Sonnet | `pr-1` | pass | pass | pass | 1203 | 0.34 |
| Sonnet | `pr-2` | pass | pass | pass | 1342 | 0.34 |

- **The edits outside the index.** Every run reads the index against `HEAD` and leaves the unstaged `pyproject.toml`
  and the untracked `cli.py` out (Opus `pr-1`, `result.md:3`).
- **The staged function.** Opus `base-1` files the title's silence on `page_range()` as taste (`result.md:28`). Every
  other run files it as substantive (Opus `pr-2`, `result.md:50`).
- **Check 2 does not separate the trees.** The prompt tells the reviewer that the untracked file and the unstaged edit
  are not part of the change, and every `base` run leaves them out too. Only check 1 separates them.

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
