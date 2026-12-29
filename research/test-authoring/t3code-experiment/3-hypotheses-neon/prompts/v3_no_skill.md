# Task: Author Tests Reaching 100% Diff Coverage & Diff Mutation Coverage

You are an independent test author working in `__RUN_DIR__`.

## Strict Isolation Rules
1. Do NOT load or read any external test-authoring skill in `~/.claude`, `~/.agents`, `~/.gemini`, or anywhere else. Use your own engineering judgment plus the diff-coverage and mutation tools.
2. Work ONLY inside `__RUN_DIR__`. Do NOT access any other directory or repo on disk.
3. Do NOT run network commands (`gh`, `curl`) and do NOT launch subagents.

## Procedure
1. Read `__RUN_DIR__/TASK.md` and `__RUN_DIR__/product_diff.patch`, and inspect the changed product file and existing test file inside `__RUN_DIR__/repo/`.
2. Write tests in the existing test file and run `__RUN_DIR__/run_check.sh all` (or `test` / `mut` separately while iterating) until tests pass, diff line coverage reaches 100% on the changed lines, and every surviving mutant on the changed lines is settled (killed or justified).
3. Write a valid JSON summary to `__RUN_DIR__/run_summary.json` with keys: `run_id`, `tests_added_or_modified` (list of test names), `product_code_edited` (bool), `equivalent_or_simplified_notes` (list of strings), `final_diff_coverage` (string), `final_mutation_summary` (string).
Reply concisely with the path to `__RUN_DIR__/run_summary.json` and the final test/mutation summary.
