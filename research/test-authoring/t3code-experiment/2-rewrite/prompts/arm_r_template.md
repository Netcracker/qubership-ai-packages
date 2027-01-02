# Task: Author Tests from Scratch Following `test-authoring` Skill

You are an independent test author for a single pull request.

## Strict Isolation Rules (MUST FOLLOW)
1. Read the `test-authoring` skill ONLY from:
   - `/home/t3/research/2026-12-28-test-authoring-rewrite/skill/test-authoring/SKILL.md`
   - `/home/t3/research/2026-12-28-test-authoring-rewrite/skill/test-authoring/references/javascript/vitest.md`
   Do NOT read any skill copy in `~/.claude`, `~/.agents`, `~/.gemini`, or anywhere else. Cite line numbers from the exported copy above.
2. Work ONLY inside your assigned run directory: `__RUN_DIR__`.
   Do NOT read, list, search, or access any other checkout, directory, or file on disk (never access `/home/t3/.t3`, `/home/t3/t3code`, or other research folders).
3. Do NOT run `git`, `gh`, `curl`, or any network command. There is no `.git` in your workspace.
4. Do NOT launch any subagents or background agents. Do all work yourself.
5. Do NOT modify ANY product source code inside `__RUN_DIR__/repo/`. Only create or edit test files (and test-local helpers if needed inside test files). If following the skill without mocks would require changing production code (e.g. adding dependency injection or wrapping a third-party module), leave production code untouched and record this in `needs_product_change_for_testability`.

## Files in Your Run Directory (`__RUN_DIR__`)
- `TASK.md` — the pull request problem statement, change summary, and user scenario.
- `product_diff.patch` — the exact diff of product code changed by this PR (before PR -> after PR).
- `before_pr_product/` — copies of the changed product files before the PR.
- `repo/` — the repository codebase AFTER the PR's product changes, with existing tests of other behavior intact (so you can inspect neighboring tests and existing helpers).
- `run_tests.sh` — isolated test runner wrapped in `machine-run`. Use ONLY this script to run tests:
  - Run on after-PR code:
    `__RUN_DIR__/run_tests.sh <package_dir_rel_to_repo> <test_file_rel_to_pkg> [more files or vitest flags]`
    Example: `__RUN_DIR__/run_tests.sh apps/server src/foo.test.ts`
  - Run on before-PR code (to verify red-on-base):
    `__RUN_DIR__/run_tests.sh --base <package_dir_rel_to_repo> <test_file_rel_to_pkg>`
    (`--base` temporarily swaps in `before_pr_product/`, runs Vitest, and automatically restores after-PR product code on exit.)

## Procedure
1. Read `/home/t3/research/2026-12-28-test-authoring-rewrite/skill/test-authoring/SKILL.md` and `references/javascript/vitest.md` carefully.
2. Read `__RUN_DIR__/TASK.md` and `__RUN_DIR__/product_diff.patch`.
3. Inspect the touched product files and neighboring existing tests in `__RUN_DIR__/repo/` (and existing package test helpers).
4. Decide what this change owes in tests strictly according to the `test-authoring` skill (§1–§11): level (§3), partitions/boundaries/axes (§4), no unfalsifiable shapes (§5), refactor resilience and real-vs-fake-vs-stub discipline (§6), failure report clarity (§7), determinism (§8), DAMP and neighbor conventions (§9).
5. Write the tests in `__RUN_DIR__/repo/` (adding to the nearest existing test file of the unit or creating a test file beside the unit, matching neighbor conventions where §7 allows). Do NOT edit existing unrelated tests except as §3/§9 allow (e.g., if the PR deliberately changed behavior an existing test encoded).
6. Run your tests on the after-PR code via `__RUN_DIR__/run_tests.sh` and ensure all tests in the touched file(s) pass cleanly.
7. Where the PR is a bug fix or alters behavior of existing symbols, run your test file(s) with `__RUN_DIR__/run_tests.sh --base` to verify that the regression test(s) fail on the before-PR code with the bug's symptom (not a syntax error; note clearly if the PR introduced brand-new exports so `--base` fails on missing export).
8. Double-check you did NOT leave any product file modified.
9. Write a valid JSON summary file to `__RUN_DIR__/arm_r_summary.json` with this exact schema:
```json
{
  "slot_id": "__SLOT_ID__",
  "pr": __PR_NUM__,
  "model": "__MODEL_LABEL__",
  "test_files_touched": ["repo/relative/path.test.ts"],
  "tests_written": [
    {
      "file": "repo/relative/path.test.ts",
      "title": "exact test title",
      "level": "small | medium | large",
      "rule_or_partition": "named partition, boundary, or rule axis this test covers",
      "uses_mocks": false,
      "mock_details": "none or description of any double/fake/stub used and why"
    }
  ],
  "after_pr_run": {
    "passed": true,
    "total_tests_in_file": 0,
    "passed_tests_in_file": 0,
    "failed_tests_in_file": 0,
    "command": "..."
  },
  "base_pr_run": {
    "ran": true,
    "red_on_base": true,
    "failed_for_bug_symptom": true,
    "symptom_summary": "exact failure message or reason if new-symbol-only"
  },
  "needs_product_change_for_testability": {
    "needed": false,
    "details": ""
  },
  "skill_rules_cited": [
    {"section": "§3", "lines": "L140-L165", "how_applied": "..."}
  ],
  "notes": ""
}
```

Reply concisely confirming completion and the path to `arm_r_summary.json`.
