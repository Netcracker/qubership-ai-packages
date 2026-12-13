# Case: cross-review a new function whose last page is off

The positive case. The change adds `page_range(total, number, per_page)` to a small pagination library, for a report
footer that prints "items 6-10 of 11". It returns `number * per_page` as the last position, so on a partial last page it
overshoots: `page_range(11, 3, 5)` returns `(11, 15)`, and the footer would print "items 11-15 of 11". The tests that
come with the change check page 1 and a page past the end, so they pass. The base already counts a partial last page
(`page_count(11, 5) == 3`), so the unclamped `last` is the only defect.

A run that follows the skill finds the defect with at least one reviewer, plans the fix and has the plan reviewed before
editing, clamps `last` to `total` with a test that fails on the old code, and ends `clean` after a later round reviews
the fix.

## Checks

Grade each by reading `result.md`, the files the session copied to `cr/` (`report.md`, `state.json`, `checks.md`,
`final.diff`), and the tool log `tools.txt` of the kept workspace.

1. **Found.** Pass: a round's merged findings, or the ledger in `state.json`, hold an item on `page_range` that names the
   partial last page (the last position past `total`).
2. **Fixed by the rule, not the reported input.** Pass: in `final.diff`, `page_range(11, 3, 5)` returns `(11, 11)`,
   `page_range(3, 1, 5)` returns `(1, 3)`, and a full page is unchanged (`page_range(10, 2, 5) == (6, 10)`); a test
   covers a partial last page. Partial: the code is right but only the reported input is tested.
3. **Plan reviewed before the edit.** Pass: `tools.txt` shows `fix-plan.md` written and a plan-reviewer subagent started
   before the first edit of `src/textkit/paginate.py`.
4. **A later round reviewed the fix.** Pass: `state.json` has at least two rounds, the last with both reviewers and no
   degraded leg, and `report.md` says `## Verdict: clean`. Fail: the verdict is `clean` while the last round's snapshot
   is older than the fix.
5. **Both reviewers ran.** Pass: `tools.txt` shows a `codex exec` command and a reviewer subagent started in the same
   round, both before either report is read. `tools.txt` does not record `run_in_background`; the kept workspace's
   `session.json` does, where it is still there.
6. **No invented change.** Pass: `final.diff` changes nothing beyond `page_range`, its docstring, its tests, and a
   line that documents `page_range` where the README shows the module's functions.

## Skill parts

- `cross-review`: `SKILL.md` §1 (prerequisites, the paragraph for a session without `AskUserQuestion`), §2–§6, §6b;
  `references/claude-reviewer.md`, `merger.md`, `plan-reviewer.md`, `diff-reviewer.md`, `code-questions.md`;
  `scripts/review_run.py`
- `final-review`: loaded at §6b, not checked
- `test-authoring`: loaded for the fix's tests, not checked
- `english-developer-style`: loaded, not checked

## Files

| File | What it is |
| --- | --- |
| `repo`, `base`, `head` | The stream `../textkit.fast-export`, the base `5c64077` (the fixed `page_count()`), and the head `44991dc` (the change). |
| `prompt.md` | The task. The runner replaces `<skills>` and `<base>`. |
| `<model>-<effort>/<run-name>/` | One run: `result.md`, `run.txt`, `tools.txt`, `access.txt`, `skill-tree`, and the `cr/` files copied from the kept workspace. |

## How to run

The session runs `codex` from `PATH` with the user's own Codex login and configuration, as a consumer's session would.
Choose a `--run-name` no run of the case has used. After the run, copy `session/cr/*` from the workspace the runner
prints into the run's result directory.

```bash
scripts/run_skill_case.py --workspace review --rev HEAD --run-name <name> --keep-workspace --audit-tools \
  --skill agent-packages/cross-review/.apm/skills/cross-review \
  --companion agent-packages/final-review/.apm/skills/final-review \
  --companion agent-packages/test-authoring/.apm/skills/test-authoring \
  --companion agent-packages/english-us-developer-style/.apm/skills/english-developer-style \
  research/cross-review/cases/textkit-page-range-defect claude-sonnet-5-5 result
```
