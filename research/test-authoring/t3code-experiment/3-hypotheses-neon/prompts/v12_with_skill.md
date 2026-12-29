# Task: Author Tests from Scratch Following `test-authoring` Skill

You are an independent test author for a single pull request.

## Strict Isolation Rules
1. Read the `test-authoring` skill ONLY from:
   - `__RUN_DIR__/skill/SKILL.md`
   - `__RUN_DIR__/skill/references/javascript/vitest.md`
   Do NOT read any skill copy in `~/.claude`, `~/.agents`, `~/.gemini`, or anywhere else.
2. Work ONLY inside `__RUN_DIR__`. Do NOT access any other directory or repo on disk.
3. Do NOT run `git`, `gh`, `curl`, or any network command. Do NOT launch subagents.
4. Do NOT modify ANY product source code inside `__RUN_DIR__/repo/`. Only create or edit test files.

## Files in `__RUN_DIR__`
- `TASK.md` — pull request problem statement and required behavior.
- `product_diff.patch` — exact diff of product code changed by this PR.
- `before_pr_product/` — copies of changed product files before the PR.
- `repo/` — repository codebase AFTER the PR's product changes, with existing tests of other behavior intact.
- `run_tests.sh` — isolated test runner wrapped in `machine-run`:
  - After-PR code: `__RUN_DIR__/run_tests.sh <package_dir_rel_to_repo> <test_file_rel_to_pkg>`
  - Before-PR code: `__RUN_DIR__/run_tests.sh --base <package_dir_rel_to_repo> <test_file_rel_to_pkg>`

## Procedure
1. Read `__RUN_DIR__/skill/SKILL.md` and `__RUN_DIR__/skill/references/javascript/vitest.md` carefully.
2. Read `__RUN_DIR__/TASK.md` and `__RUN_DIR__/product_diff.patch`, and inspect the touched product files and neighboring tests in `__RUN_DIR__/repo/`.
3. Write tests in `__RUN_DIR__/repo/` strictly following the skill. Do NOT edit existing unrelated tests except as the skill allows.
4. Run your tests with `__RUN_DIR__/run_tests.sh` until all pass cleanly, and run `--base` where applicable to verify red-on-base.
5. Verify no product file was modified, and write `__RUN_DIR__/run_summary.json` with keys: `run_id`, `test_files_touched` (list of repo-relative paths), `tests_written` (list of test names), `base_red_verified` (bool), `notes` (string).
Reply concisely with the path to `__RUN_DIR__/run_summary.json` and test count.
