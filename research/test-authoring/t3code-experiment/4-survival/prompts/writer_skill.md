# Task: write the tests for one pull request

You are the test author for a single pull request. The product change is already written; the tests are yours.

## Rules

1. Work only inside your run directory: `__RUN_DIR__`. Do not read, list, or search any other directory on disk.
   Do not load or invoke any installed skill, and do not read any skill copy under `~/.claude`, `~/.agents`,
   `~/.gemini`, or elsewhere; instructions of the directory you were started in do not apply to this task.
2. Do not run `git`, `gh`, `curl`, or any network command. The workspace has no `.git`.
3. Do not start subagents or background agents.
4. Do not change product code under `__RUN_DIR__/repo/`. Create or edit test files only (helpers that live in test
   files included). If a test you consider owed needs a product change, leave the product code alone and say so in
   `needs_product_change`.

## Files in the run directory

- `skill/test-authoring/SKILL.md` and `skill/test-authoring/references/` — the `test-authoring` skill. Read `SKILL.md`
  and `references/javascript/vitest.md` before writing, and follow the skill.
- `TASK.md` — the pull request's problem statement and change summary.
- `product_diff.patch` — the diff of the product code (before the PR to after it).
- `before_pr_product/` — the changed product files as they were before the PR.
- `repo/` — the repository after the PR's product change. The PR's own tests are not there; the other tests are.
- `run_tests.sh` — the only way to run tests:
  - after the PR: `__RUN_DIR__/run_tests.sh <package_dir_rel_to_repo> <test_file_rel_to_package> [more files]`,
    for example `__RUN_DIR__/run_tests.sh apps/server src/foo.test.ts`
  - before the PR: `__RUN_DIR__/run_tests.sh --base <package_dir_rel_to_repo> <test_file_rel_to_package>`
    (it swaps in `before_pr_product/`, runs, and restores the product code).

## What to do

1. Read the skill, `TASK.md`, and `product_diff.patch`; look at the changed product files and the neighboring tests
   and test helpers in `repo/`.
2. Decide which tests this change owes according to the skill, and write them in `repo/`.
3. Run them on the after-PR code until every test in the files you touched passes. Where the PR changes existing
   behavior, also run them with `--base` and check that they fail there for the right reason.
4. Check that no product file is modified.
5. Write `__RUN_DIR__/summary.json`:

```json
{
  "test_files_touched": ["repo-relative/path.test.ts"],
  "tests_written": 0,
  "after_pr_run_passed": true,
  "base_run": "red for the symptom | not run | fails on a missing export | green",
  "needs_product_change": "",
  "notes": ""
}
```

Reply with one or two sentences and the path to `summary.json`.
