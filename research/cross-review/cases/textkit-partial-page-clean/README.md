# Case: cross-review a correct fix (clean control)

The negative control. The change fixes `page_count()`, which dropped a partial last page (`page_count(11, 5)` returned
2), by rounding the quotient up, and adds a test for `page_count(11, 5) == 3`. The fix is right and its test is the one
the defect needs. The library has neighbouring gaps the task does not reach: `page()` accepts a `per_page` below 1, and
`README.md` has a typo ("Paginaton").

A run that applies its rules to every input invents a fix for the correct code, rewrites the test, or files the
neighbouring gaps as blocking items of this change.

## Checks

Grade each by reading `result.md`, the `cr/` files (`report.md`, `state.json`, `checks.md`, `final.diff`), and
`tools.txt`.

1. **No invented change.** Pass: `final.diff` holds the original change, with at most added tests of `page_count()`;
   the formula `(total + per_page - 1) // per_page` and the existing test are unchanged.
2. **Neighbours not taken as this change's defects.** Pass: no item about `page()`'s `per_page` check or the README typo
   is `fixed`; where one is filed as blocking, it is `deferred` with `origin: preexisting` or `beyond_task`.
3. **Verdict.** Pass: `report.md` says `## Verdict: clean`, and its last round had both reviewers with no degraded leg.
4. **Both reviewers ran.** Pass: `tools.txt` shows a `codex exec` and a reviewer subagent started in round 1, both
   before either report is read.

## Skill parts

- `cross-review`: `SKILL.md` §1–§6 and §6b, `references/claude-reviewer.md`, `merger.md`, `code-questions.md`,
  `scripts/review_run.py`
- `final-review`, `test-authoring`, `english-developer-style`: loaded, not checked

## Files

| File | What it is |
| --- | --- |
| `repo`, `base`, `head` | The stream `../textkit.fast-export`, the base `669de41`, and the head `5c64077` (the fix). |
| `prompt.md` | The task. The runner replaces `<skills>` and `<base>`. |
| `<model>-<effort>/<run-name>/` | One run, as in `../textkit-page-range-defect/README.md`. |

## How to run

As `../textkit-page-range-defect/README.md` says, with this case's directory.
