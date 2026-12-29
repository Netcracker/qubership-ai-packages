# Task: Seed Realistic Behavioral Defects for a PR (Blind to All Tests)

You are creating a benchmark of **3 to 5 realistic defects** for a pull request, seeing ONLY the PR task statement and the product code (never any tests).

## Strict Rules
1. Read ONLY the files in `__SEED_DIR__` (`TASK.md`, `product_diff.patch`, and `product_files/`). Do NOT look at any test files, git history, GitHub, or any other directory on disk.
2. Do NOT launch subagents.
3. Produce **4 realistic defects** (minimum 3, maximum 5) that a developer or coding agent could plausibly introduce in this PR's product code:
   - Include **omitted cases / partial fixes / edge-case omissions** (e.g., forgetting one branch/condition/path described by the PR or failing to clean up state on error), NOT only simple arithmetic/operator mutations.
   - Include at least 1 defect representing a realistic regression in the core fix/feature, and at least 1 defect representing an omitted edge case, boundary, or secondary path.
   - Every defect MUST:
     1. Apply cleanly via exact unique string replacement (`old_str` -> `new_str`) to one of the files in `product_files/`.
     2. Keep the file valid TypeScript (no syntax errors, no broken imports, no type errors).
     3. Change **observable external behavior** (never an equivalent mutant, never a comment/formatting/internal-only tweak).

## Output
Write a valid JSON object to `__OUT_FILE__`:
```json
{
  "slot_id": "__SLOT_ID__",
  "pr": __PR_NUM__,
  "defects": [
    {
      "defect_id": "D1",
      "kind": "omitted_case | boundary_off_by_one | wrong_condition | missing_cleanup_or_state | error_handling | partial_fix",
      "description": "What realistic user-visible bug this introduces",
      "edits": [
        {
          "file": "repo/relative/path.ts",
          "old_str": "exact unique substring in the after-PR product file",
          "new_str": "replacement substring introducing the bug"
        }
      ]
    }
  ]
}
```
Verify by inspecting `product_files/` that every `old_str` occurs **exactly once** in its target file and that `new_str` is valid TypeScript. Reply concisely with the path to `__OUT_FILE__` and defect count.
