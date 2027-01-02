# Task: Blind Audit of Seeded Defects Against PR Statement & Product Behavior

You are auditing 60 seeded defects (15 PRs × 4 defects) to decide — **blind**, without seeing any test suite or test results — whether each defect is valid and genuinely defined by the PR's task statement or observable product behavior.

## Strict Rules
1. Read ONLY `__INPUT_FILE__`. Do NOT access git, GitHub, any repo checkout, or any other directory.
2. Do NOT launch subagents.
3. For each PR and each of its 4 defects (`D1`–`D4`), check:
   - `defined_by_statement`: does `task_statement` explicitly or implicitly promise the behavior this defect breaks?
   - `defined_by_product_behavior`: even if the brief `task_statement` omits a detail, does the PR's `product_diff` establish an observable user-facing / API-contract behavior (return value, state transition, error/fallback, persistence, security/redaction, UI rendering, retry/timeout) that this defect breaks — vs an arbitrary internal implementation quirk, dead/unreachable branch, or equivalent mutation?
   - `include`: `true` if the defect breaks an observable behavior defined by the task statement OR by the PR's product behavior (`defined_by_statement || defined_by_product_behavior`) AND is not a no-op/equivalent/internal-only mutation; `false` otherwise.
   - `exclude_reason`: `null` if `include: true`, else a concise 1-sentence reason (e.g., `"equivalent_mutation"`, `"internal_only_no_observable_effect"`, `"undefined_by_statement_or_contract"`, `"unrealistic_syntax_or_type_break"`).

## Output
Write a valid JSON array (one object per defect = 60 objects, in PR/defect order) to `__OUT_FILE__`:
```json
[
  {
    "slot_id": "M01",
    "defect_id": "D1",
    "defined_by_statement": true,
    "defined_by_product_behavior": true,
    "include": true,
    "exclude_reason": null,
    "rationale": "1 sentence"
  }
]
```
Reply concisely with the path to `__OUT_FILE__` and count of included vs excluded defects.
