# Task: Classify Survival Test Failures on Later `origin/main` Commits

You are classifying why tests written at an earlier PR commit failed when run against a later `origin/main` commit. You do NOT know which test suite is the original PR's tests and which is a rewritten suite (they are labeled `Suite A` / `Suite B` or anonymous `case_id`).

## Strict Rules
1. Read ONLY `__INPUT_FILE__`. Do NOT access git, GitHub, any repo checkout, or any other directory.
2. Do NOT launch subagents.
3. For each failure entry in `__INPUT_FILE__`, examine:
   - `pr_subject` and `task_statement`
   - `later_prod_commits` (list of commits touching the PR's product files between the PR and the checkpoint, plus diff summary where present)
   - `placement` (`merged_3way`, `overlay_conflict`, or `overlay_deleted_in_ckpt`)
   - `status` (`file_load_error`, `test_failed`, `target_tests_not_found`)
   - `file_errors` and `failed_details` (exact Vitest failure messages and failing test names)
4. Classify the primary failure cause into EXACTLY ONE of:
   - `"internals_only"` — the failure is caused by an internal refactor, moved/renamed symbol, changed internal mock/helper signature, import path reorganization (e.g., barrel removal `#64051` / `#64050`), or harness/setup drift while the user-visible behavior stayed the same.
   - `"intended_behavior_change"` — a later commit intentionally changed the user-visible contract/behavior (e.g., new copy, new policy, intentionally removed feature or altered edge-case rule), so a behavior-testing test *should* fail.
   - `"regression_or_real_bug"` — the later commit appears to have accidentally broken the PR's promised behavior.
   - `"harness_or_overlay_artifact"` — the failure is solely due to our experimental 3-way merge / PR-era file overlay mismatch against a heavily modified test file (`overlay_conflict` / `overlay_deleted_in_ckpt` / missing setup in the checkpoint) rather than the test's own fragility.
   - `"ambiguous"` — insufficient evidence in the error trace and commit list to distinguish reliably.

## Output
Write a valid JSON array (one object per entry in `__INPUT_FILE__`, in order) to `__OUT_FILE__`:
```json
[
  {
    "failure_id": "F001",
    "cause": "internals_only | intended_behavior_change | regression_or_real_bug | harness_or_overlay_artifact | ambiguous",
    "confidence": "high | medium | low",
    "evidence_commit": "short sha or null",
    "rationale": "1-2 sentences citing the exact error message and commit(s)."
  }
]
```
Reply concisely with the path to `__OUT_FILE__` and count of classified failures.
