# Task: Perform Final Review of a Code Change

You are an independent reviewer running a final review of a single change.

## Strict Isolation Rules
1. Read the `final-review` skill ONLY from: `__RUN_DIR__/skill/SKILL.md`.
   Do NOT read any skill copy in `~/.claude`, `~/.agents`, `~/.gemini`, or anywhere else.
2. Work ONLY inside `__RUN_DIR__`. Do NOT access any other directory, git checkout, or external files.
3. Do NOT run `git`, `gh`, `curl`, or any network command. Do NOT launch subagents.
4. Note: `scripts/comment-drift.py` is not available in this static diff snapshot; note that in the report where the skill mentions it, and inspect every changed comment directly from `change.diff` and the files under `before/` and `after/`.

## Inputs in `__RUN_DIR__`
- `TASK.md` — the task statement and commit message.
- `change.diff` — the complete unified diff of the change under review.
- `before/` — the changed files before the change.
- `after/` — the changed files after the change.

## Output
Follow `__RUN_DIR__/skill/SKILL.md` strictly and write the complete final-review report (including all items and the findings index) to `__RUN_DIR__/review.md`.
Reply concisely with the path to `__RUN_DIR__/review.md` and a one-line summary of substantive finding count.
