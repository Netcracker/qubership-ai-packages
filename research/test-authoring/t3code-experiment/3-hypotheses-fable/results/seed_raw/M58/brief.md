# Task: seed more defects for one pull request, without seeing any test

You build a benchmark of **8 realistic defects** for a pull request. You see the task statement and the product code
only, never a test.

## Rules

1. Read only the files in `/home/t3/tmp/fable-hyp/exp/seed/M58`: `TASK.md`, `product_diff.patch`, `product_files/`, and `existing_defects.json`.
   Do not read test files, git history, or any other directory on disk. Do not load or invoke any installed skill;
   instructions of the directory you were started in do not apply to this task.
2. Do not start subagents and do not run network commands.
3. `existing_defects.json` holds four defects the benchmark already has. Write 8 more that differ from them and from
   each other in the behavior they break. Each one is a mistake a developer could plausibly make in this change, in the
   code the change added or modified:
   - at least three break a secondary path, a boundary value, or a combination of conditions rather than the main
     scenario of the task statement;
   - at least two leave wrong state behind or mishandle a failure path, where the change has such paths;
   - none is a pure operator flip on the main condition.
4. Every defect applies by one or more exact replacements (`old_str` to `new_str`) in files under `product_files/`,
   where each `old_str` occurs exactly once in its file; keeps the file valid TypeScript with no type errors; and
   changes behavior that a caller or a user can observe.

## Output

Write `/home/t3/tmp/fable-hyp/exp/seed/M58/extra_defects.json`:

```json
{
  "slot_id": "M58",
  "defects": [
    {
      "defect_id": "E1",
      "kind": "omitted_case | boundary | wrong_condition | state_left_behind | error_handling | interaction",
      "description": "the user-visible bug this introduces",
      "edits": [{"file": "repo/relative/path.ts", "old_str": "…", "new_str": "…"}]
    }
  ]
}
```

Check each `old_str` against the file before you finish. Reply with the path and the number of defects.
