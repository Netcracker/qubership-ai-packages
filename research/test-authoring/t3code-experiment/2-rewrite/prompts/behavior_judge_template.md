# Task: Blind Behavior-Coverage Comparison of Two Test Suites (Suite A vs Suite B)

You are comparing two test suites written for the same pull request, labeled **Suite A** and **Suite B**. You do NOT know which suite came from which author or method. Do not guess their origin; judge solely on observable behaviors verified.

## Strict Rules
1. Read ONLY `__INPUT_FILE__`. Do NOT access git, GitHub, any repo checkout, or any other directory.
2. Do NOT launch subagents.
3. For each PR in `__INPUT_FILE__`, read:
   - `task_statement`
   - `product_diff`
   - `suite_A` (the added/modified test code of Suite A)
   - `suite_B` (the added/modified test code of Suite B)
4. Enumerate concrete **observable behaviors** verified by assertions (not merely executed, and not pure internal call-order checks unless the call itself is an external side effect):
   - `behaviors_both`: observable behaviors meaningfully asserted by BOTH A and B.
   - `behaviors_only_A`: observable behaviors meaningfully asserted ONLY by A.
   - `behaviors_only_B`: observable behaviors meaningfully asserted ONLY by B.
   - `internal_only_A`: count of tests in A that mostly assert internal mechanics/mocks rather than observable behavior.
   - `internal_only_B`: count of tests in B that mostly assert internal mechanics/mocks rather than observable behavior.
   - `stronger_behavioral_coverage`: `"A" | "B" | "tie"` + 1-2 sentence rationale.

## Output
Write a valid JSON array (one entry per PR in `__INPUT_FILE__`) to `__OUT_FILE__`:
```json
[
  {
    "pair_id": "P01",
    "behaviors_both": ["..."],
    "behaviors_only_A": ["..."],
    "behaviors_only_B": ["..."],
    "internal_only_A": 0,
    "internal_only_B": 0,
    "stronger_behavioral_coverage": "A | B | tie",
    "rationale": "1-2 sentences"
  }
]
```
Reply concisely with the path to `__OUT_FILE__` and pair count.
