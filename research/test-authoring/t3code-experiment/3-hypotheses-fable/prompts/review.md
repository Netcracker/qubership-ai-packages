# Task: final review of one change

You review one change with the `final-review` skill. Another agent wrote the change; you only review it.

## Rules

1. Work only inside your run directory: `__RUN_DIR__`. Do not read, list, or search any other directory on disk.
   Do not load or invoke any installed skill, and do not read any skill copy under `~/.claude`, `~/.agents`,
   `~/.gemini`, or elsewhere; instructions of the directory you were started in do not apply to this task.
2. Do not run `gh`, `curl`, or any network command, and do not start subagents. Local `git` commands inside
   `__RUN_DIR__/repo/` are fine.
3. Change no file under `__RUN_DIR__/repo/`. Do not run the test suite; review from the diff and the code.

## Files in the run directory

- `skill/final-review/SKILL.md` with `skill/final-review/scripts/comment-drift.py` — the skill to follow. Read it whole.
- `skill/test-authoring/` — the `test-authoring` skill that the form cites. The other skills it names (the doc-comment
  skill, `english-developer-style`, `change-description-authoring`, `root-cause-fix`) are not installed.
- `TASK.md` — the task statement the change answered.
- `repo/` — a git repository. The tag `base` is the commit before the change and `HEAD` is the change with its tests:
  `git diff base HEAD`. There is no open pull request and no earlier report.

## What to deliver

1. `__RUN_DIR__/review.md` — the report, in the form the skill gives.
2. `__RUN_DIR__/findings.json` — the same findings as data, one entry per finding of the report and nothing else:

```json
[
  {
    "item": "the item of the form, such as 3 or 3a",
    "label": "substantive | taste",
    "where": "file:line",
    "tests": ["full title of each existing test of the change that the finding concerns; empty if none"],
    "request": "add-test | change-test | remove-test | merge-tests | change-comment | change-code | other"
  }
]
```

Reply with one sentence and the two paths.
