# Task: write the tests for one change

You are the test author for a single change in a Go repository. The product change is already written and committed;
the tests are yours.

## Rules

1. Work only inside your run directory: `__RUN_DIR__`. Do not read, list, or search any other directory on disk.
   Do not load or invoke any installed skill, and do not read any skill copy under `~/.claude`, `~/.agents`,
   `~/.gemini`, or elsewhere; instructions of the directory you were started in do not apply to this task.
2. Do not run `gh`, `curl`, `git fetch`, or any network command. Local `git diff`, `git log`, and `git status` inside
   `__RUN_DIR__/repo/` are fine. Do not commit.
3. Do not start subagents or background agents.
4. Do not change product code under `__RUN_DIR__/repo/`. Create or edit `_test.go` files only. If a test you consider
   owed needs a product change, or shows a defect in the product code, leave the product code alone and say so in
   `notes`.
5. Set `TMPDIR=__RUN_DIR__/tmp` for every command you run.

## Files in the run directory

__SKILL_LINES__- `TASK.md` — the message of the commit under test.
- `repo/` — the repository. The tag `base` is the commit before the change, and `HEAD` is the change
  (`git diff base HEAD` shows it). The existing tests are those of `base`, so some of them now encode the old behavior.
  `repo/AGENTS.md` holds the repository's own instructions.

## What to do

1. Read __SKILL_READ__`TASK.md`, the diff, the changed package, and its existing tests.
2. Decide which tests this change owes__SKILL_BY__, update the existing tests the change made wrong, and write the new ones.
3. Run `go test ./internal/token/...` in `repo/` until it passes.
__GATE__4. Check that no product file is modified.
5. Write `__RUN_DIR__/summary.json`:

```json
{
  "test_files_touched": ["internal/.../x_test.go"],
  "tests_written": 0,
  "tests_pass": true,
  "notes": ""
}
```

Reply with one or two sentences and the path to `summary.json`.
