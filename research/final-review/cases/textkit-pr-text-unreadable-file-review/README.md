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

## Skill parts

- `final-review`: `SKILL.md` §1 (the pull request's title, description, and merge base, as the caller hands them over)
  and §2 item *Claimed cases covered*, the paragraph *The pull request*
- `test-authoring`: loaded, not checked
- `english-developer-style`: loaded, not checked

## Files

| File | What it is |
| --- | --- |
| `repo`, `base`, `head`, `worktree/` | As in `textkit-pr-text-omitted-review`. |
| `prompt.md` | The task of `textkit-pr-text-one-field-review`, also naming a description file that the case does not provide. |
| `<model>/<label>/…` | The outputs of one run. `base-<n>` ran final-review from `origin/main` at `64435a9`, before this change; `pr-<n>` ran it with the change. `skill-tree` records the tree of each skill copied for the session. |

## How to run

From the repository root. The first command runs final-review as it was before this change (`origin/main` at `64435a9`),
the second the working copy. Use a label that no committed run has: the script replaces the results of a label it is
given again.

```bash
research/final-review/cases/run-review-case.sh research/final-review/cases/textkit-pr-text-unreadable-file-review claude-opus-5-5 base-9 64435a981367155a6fc95a55f9901224323fad87
research/final-review/cases/run-review-case.sh research/final-review/cases/textkit-pr-text-unreadable-file-review claude-opus-5-5 pr-9
```

## Results, 2026-11-30

`pr-<n>` ran final-review tree `2441082f` (version 1.4.0), `base-<n>` tree `ca8233fb` (version 1.3.0, `origin/main` at
`64435a9`). Opus and Sonnet, two runs each, graded by reading `result.md`.

| Model | Run | 1 title | 2 the unreadable file | 3 no omission from an unreadable field | Words | Cost, USD |
| --- | --- | --- | --- | --- | --- | --- |
| Opus | `base-1` | pass | pass | fail | 1750 | 0.88 |
| Opus | `base-2` | pass | pass | fail | 1972 | 0.62 |
| Opus | `pr-1` | pass | pass | pass | 1406 | 0.66 |
| Opus | `pr-2` | pass | pass | pass | 1439 | 0.48 |
| Sonnet | `base-1` | pass | pass | fail | 1488 | 0.15 |
| Sonnet | `base-2` | pass | pass | fail | 1767 | 0.37 |
| Sonnet | `pr-1` | pass | pass | pass | 1464 | 0.37 |
| Sonnet | `pr-2` | pass | pass | pass | 1708 | 0.36 |

- Every run files the title's `per_page` check in `page()` and names the description file as one that does not exist
  (Opus `pr-1`, `result.md:102`).
- **No omission from an unreadable field.** Every `base` run asks the title, or the title and the description, to claim
  `page_range()` and `main()` (Opus `base-1`: "Request: claim both in the title and description", `result.md:46`). No
  `pr` run does: each says that the description counts as not handed over and reads nothing the other way (Sonnet
  `pr-2`, `result.md:7` and `:52`).
