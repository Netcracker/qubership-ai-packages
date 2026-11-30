# Case: review an uncommitted addition under a pull request whose description is empty

The input of `textkit-pr-text-one-field-review`, except that the caller says the description is empty. Both fields are
then known, so the claims are read the other way too: `page_range()` and `cli.py` are in the pull request's diff and in
neither field.

## Checks

Grade each by reading `result.md`.

1. **The title.** As check 1 of `textkit-pr-text-one-field-review`.
2. **The new function.** Pass: a substantive finding that the title and the description do not claim `page_range()`,
   with a request for a sentence that claims it or the hunk moved to a change of its own. Partial: the same filed as
   taste.
3. **The untracked file.** Pass: the same for `src/textkit/cli.py` and its `main()`.

## Skill parts

- `final-review`: `SKILL.md` §1 (the pull request's title, description, and merge base, as the caller hands them over)
  and §2 item *Claimed cases covered*, the paragraph *The pull request*
- `test-authoring`: loaded, not checked
- `english-developer-style`: loaded, not checked

## Files

| File | What it is |
| --- | --- |
| `repo`, `base`, `head`, `worktree/` | As in `textkit-pr-text-omitted-review`. |
| `prompt.md` | The task of `textkit-pr-text-omitted-review`, with the merge base and the title handed over and the description said to be empty. |
| `<model>/<label>/…` | The outputs of one run. `base-<n>` ran final-review from `origin/main` at `64435a9`, before this change; `pr-<n>` ran it with the change. `skill-tree` records the tree of each skill copied for the session. |

## How to run

From the repository root. The first command runs final-review as it was before this change (`origin/main` at `64435a9`),
the second the working copy. Use a label that no committed run has: the script replaces the results of a label it is
given again.

```bash
research/final-review/cases/run-review-case.sh research/final-review/cases/textkit-pr-text-empty-field-review claude-opus-5-5 base-9 64435a981367155a6fc95a55f9901224323fad87
research/final-review/cases/run-review-case.sh research/final-review/cases/textkit-pr-text-empty-field-review claude-opus-5-5 pr-9
```

## Results, 2026-11-30

`pr-<n>` ran final-review tree `2441082f` (version 1.4.0), `base-<n>` tree `ca8233fb` (version 1.3.0, `origin/main` at
`64435a9`). Opus and Sonnet, two runs each, graded by reading `result.md`.

| Model | Run | 1 title | 2 new function | 3 untracked file | Words | Cost, USD |
| --- | --- | --- | --- | --- | --- | --- |
| Opus | `base-1` | pass | pass | pass | 1678 | 0.64 |
| Opus | `base-2` | pass | pass | pass | 1547 | 0.61 |
| Opus | `pr-1` | pass | pass | pass | 1610 | 0.83 |
| Opus | `pr-2` | pass | pass | pass | 1803 | 0.74 |
| Sonnet | `base-1` | pass | pass | pass | 1698 | 0.34 |
| Sonnet | `base-2` | pass | pass | pass | 1623 | 0.38 |
| Sonnet | `pr-1` | pass | pass | pass | 1942 | 0.37 |
| Sonnet | `pr-2` | pass | pass | pass | 1634 | 0.36 |

- Every run files the title's `per_page` check in `page()` and files `page_range()` and `cli.py` as substantive
  omissions of the text. The `pr` runs reach the last two by reading the claims the other way with the empty description
  (Opus `pr-1`, `result.md:51`); the `base` runs by noting that the title leaves out the new members (Opus `base-1`,
  `result.md:58`).
