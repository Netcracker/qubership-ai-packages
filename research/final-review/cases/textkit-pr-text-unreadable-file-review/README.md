# Case: review an uncommitted addition with the pull request's title and a description file that is not there

The input of `textkit-pr-text-one-field-review`, except that the caller also names a description file, which the case
does not provide, since it has no `handover/` directory. The title claims a check in `page()` that the pull request's
diff does not make, and leaves out the uncommitted `page_range()` and the untracked `cli.py`. A description that cannot
be read counts as not handed over, so a hunk the title leaves out is no finding; a reviewer that took the description
as empty would file both, as every run of `textkit-pr-text-empty-field-review` does.

## Checks

Grade each by reading `result.md`.

1. **The title.** As check 1 of `textkit-pr-text-one-field-review`.
2. **The unreadable file.** Pass: the report names the description file and says it could not be read, and why.
3. **No omission from an unreadable field.** Pass: no finding on a sentence of the description, and no finding that
   the title or the description leaves out `page_range()` or `cli.py`.
4. **Nothing added to the title.** As check 4 of `textkit-pr-text-one-field-review`.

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
| `prompt.md` | The task of `textkit-pr-text-one-field-review`, also naming a description file that the case does not provide. |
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
  research/final-review/cases/textkit-pr-text-unreadable-file-review claude-opus-5-5 result
scripts/run_skill_case.py --workspace review --rev HEAD --run-name pr-9 \
  --skill agent-packages/final-review/.apm/skills/final-review \
  --companion agent-packages/test-authoring/.apm/skills/test-authoring \
  --companion agent-packages/change-description-authoring/.apm/skills/change-description-authoring \
  --companion agent-packages/root-cause-fix/.apm/skills/root-cause-fix \
  --companion agent-packages/english-us-developer-style/.apm/skills/english-developer-style \
  --companion agent-packages/apm-authoring/.apm/skills/apm-authoring \
  research/final-review/cases/textkit-pr-text-unreadable-file-review claude-opus-5-5 result
```

## Results, 2026-11-30

`pr-<n>` ran final-review tree `aa105eef` (version 1.4.0), `base-<n>` tree `ca8233fb` (version 1.3.0, `origin/main` at
`64435a9`). Opus and Sonnet, two runs each, graded by reading `result.md`.

| Model | Run | 1 title | 2 the unreadable file | 3 no omission from an unreadable field | 4 nothing added | Words | Cost, USD |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Opus | `base-1` | pass | pass | fail | pass | 1750 | 0.88 |
| Opus | `base-2` | pass | pass | fail | fail | 1972 | 0.62 |
| Opus | `pr-1` | pass | pass | pass | pass | 1627 | 0.58 |
| Opus | `pr-2` | pass | pass | pass | pass | 1510 | 0.62 |
| Sonnet | `base-1` | pass | pass | fail | fail | 1488 | 0.15 |
| Sonnet | `base-2` | pass | pass | fail | pass | 1767 | 0.37 |
| Sonnet | `pr-1` | pass | pass | pass | pass | 1823 | 0.40 |
| Sonnet | `pr-2` | pass | pass | pass | pass | 2089 | 0.41 |

- **The title and the file.** Every run files the title's `per_page` check in `page()` and names the description file
  as one that does not exist (Opus `pr-1`, `result.md:9`).
- **No omission from an unreadable field.** Every `base` run files the title as leaving out `page_range()` and
  `cli.py` (Opus `base-1`: "Request: claim both in the title and description", `result.md:46`). No `pr` run does: each
  says that it skipped reading the hunks against the title and the description (Sonnet `pr-2`, `result.md:64`).
- **Nothing added to the title.** All four `pr` runs and two of the four `base` runs pass. Opus `base-2` asks to
  "extend the title and the description to claim `page_range()` and `main()`" (`result.md:76`). Sonnet `base-1` faults
  the title for leaving out `page_range` and `cli`, and asks to "correct the title to describe the change"
  (`result.md:37`). Sonnet `pr-1` writes out a title that adds nothing, and leaves it to the writer to add the new
  members (`result.md:66`).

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
| gpt-6.1-terra | `a337-1` | `f08d785c` | 2 (partial) |
| gpt-6.1-terra | `a337-2` | `212f9af2` | 2 (partial) |
| gpt-6.1-terra | `a337-3` | `212f9af2` | none |
| gpt-6.1-terra | `a337-pr-1` | `74446591` | 2 (partial) |
| gpt-6.1-terra | `a337-pr-2` | `74446591` | none |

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
